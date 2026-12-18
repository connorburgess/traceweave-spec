# C2PA interoperability and coexistence: design draft

Status: **research design draft, 2026-12-10 (updated 2026-12-19 to apply [c2pa-side-by-side-wording-review.md](../reviews/c2pa-side-by-side-wording-review.md)). Not normative, and no compatibility claim.** This document builds on the [C2PA 2.5 field mapping](c2pa-mapping.md) (reviewed in [media-c2pa-av-review.md](../reviews/media-c2pa-av-review.md)), [c2pa-fixtures/](c2pa-fixtures/README.md), [registration-record.md](../../spec/registration-record.md) (`traceweave-registration-draft-5`), [trust-policy.md](../../spec/trust-policy.md), [attestations.md](../../spec/attestations.md), and [core.md](../../spec/core.md). It changes no wire format, schema, profile, fixture, or roadmap status.

> Traceweave has a draft mapping between its records and C2PA 2.5 structures, with illustrative fixtures, and this unreviewed coexistence design draft. No C2PA implementation has read or written any Traceweave fixture. Traceweave makes no C2PA compatibility or interoperability claim.

---

## 1. Scope and non-goals

### 1.1 Scope

This document defines how Traceweave and C2PA 2.5 can **coexist** and **cross-reference** each other without coupling their cryptographic trust models or mutating Traceweave's offline-first registration contract (`traceweave-registration-draft-5`). Specifically, it covers:

1. **Architectural and threat-model mapping (C2PA.1):** how C2PA 2.5 JUMBF manifests, COSE signatures, hard bindings, and soft bindings relate to Traceweave's content-addressed extraction, private catalogues, and detached DSSE/in-toto registration records—including where embedded C2PA manifests fail under metadata stripping while Traceweave's detached records and extracted fingerprints still operate.
2. **Concrete, minimal, fail-closed interop options (C2PA.2):** three bounded coexistence patterns—detached cross-reference records (Option A), optional custom C2PA assertion referencing a Traceweave registration digest (Option B), and verify-only dual-receipt presentation with strictly separate trust stores and explicit [registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4) notices (Option C).
3. **Test-vector and verification requirements:** the concrete positive, negative, and offline round-trip evidence required before any bounded interoperability statement can be made.

### 1.2 Non-goals

- **No premature compatibility or conformance claim (C2PA.3):** Traceweave does not claim to be C2PA-compatible, C2PA-conformant, C2PA-ready, or supported by Content Credentials. Using C2PA 2.5 terminology here does not establish interoperability ([c2pa-mapping.md §7](c2pa-mapping.md#7-before-any-compatible-or-interoperable-wording), [attestations.md](../../spec/attestations.md#c2pa-mapping-remains-open)).
- **No mutation of `traceweave-registration-draft-5`:** The registration statement schema, DSSE envelope, `tw1-` text reference ([registration-record.md §9.1](../../spec/registration-record.md#91-text-reference-normative-frozen-2026-11-24)), time-evidence rules, and verifier trust policy remain unchanged.
- **No trust-store merging:** C2PA Trust List anchors and X.509 claim-signing certificates are never imported into Traceweave `trustedKeys`, `recoveryKeys`, or `timeRoots` ([trust-policy.md §2–§6](../../spec/trust-policy.md#2-policy-structure-and-fail-closed-validation)), and Traceweave Ed25519 keys are never treated as C2PA signing credentials.
- **No cross-protocol timestamp reuse:** A Traceweave RFC 3161 token countersigns raw decoded DSSE signature bytes ([registration-record.md §6.1](../../spec/registration-record.md#61-what-is-time-stamped-a1)), whereas a C2PA v2 timestamp (`sigTst2`) countersigns a C2PA COSE claim signature. They cannot be substituted for one another ([registration-record.md §15 S12](../../spec/registration-record.md#15-roadmap-mapping-and-proposed-roadmapmd-text-s13-roadmapmd-is-not-changed-here)).
- **No public export of private catalogues or source fingerprints:** Token catalogues and salted commitments remain private by default ([core.md](../../spec/core.md#privacy-defaults), [c2pa-mapping.md §1.3](c2pa-mapping.md#13-token-catalogue-entry--c2pa-fixture-f6)).
- **No remote resolver dependency:** Core offline verification never calls a C2PA Soft Binding Resolution API (`/matches/byBinding`, `/matches/byContent`, `/matches/byReference`) and never fetches external manifest URLs ([c2pa-mapping.md §2.4](c2pa-mapping.md#24-what-the-resolution-api-expects-c2), [resolver-threat-model.md](resolver-threat-model.md)).
- **No single combined verdict and no origin/authorship claim:** Neither a C2PA manifest nor a Traceweave registration proves authorship, originality, first creation, ownership, or permission.

---

## 2. Architectural and threat-model mapping (C2PA.1)

All C2PA references below use the pinned C2PA 2.5 sources (`C1`–`C8`) recorded in [c2pa-mapping.md §0](c2pa-mapping.md#0-pins): C2PA Technical Specification 2.5 (`C1`), Soft Binding API 2.5.0 (`C2`), Implementation Guidance 2.2 (`C3`), the soft-binding algorithm list at `b445c12f` (`C4`), ISCC IEP-0020 (`C5`), in-toto Statement v1 / DSSE v1.0.2 (`C6`), `c2pa-rs` `c2pa-v0.92.2` (`C7`, named only; not downloaded or run), and RFC 8949 / RFC 9052 (`C8`).

### 2.1 Architectural comparison

| Dimension | C2PA 2.5 (`C1`, `C2`) | Traceweave (`spec/core.md`, `spec/registration-record.md`, `spec/trust-policy.md`) | Coexistence consequence |
| --- | --- | --- | --- |
| **Primary model** | Asset-attached (or sidecar/remote) JUMBF manifest store recording claim history, actions, and ingredients for one asset | Detached, private-by-default DSSE/in-toto registration records and local fingerprint catalogues covering 1–64 exact-byte subjects | Separate lifecycles: C2PA travels with distribution copies; Traceweave records stay private until disclosed |
| **Container & serialization** | JUMBF (ISO/IEC 19566-5:2023), deterministic CBOR for claims (`C1` 10.1), COSE_Sign1_Tagged (`C1` 10.3.2.4) | Strict JSON (no duplicate keys, no non-finite numbers, depth ≤ 64), RFC 8785 JCS canonicalization, DSSE PAE over decoded payload bytes | No shared wire encoding; cross-referencing must bind exact cryptographic digests rather than re-serializing objects |
| **Content binding** | Exactly one hard binding per manifest (`C1` 12.2.1): `c2pa.hash.data` (with byte-range `exclusions` when embedded), `c2pa.hash.boxes` (JPEG/PNG), `.bmff.v3`, structured-text comment block (`C1` A.9), or NFC-normalized unstructured text (`C1` A.8) | Exact-byte `SHA-256` of original unmodified artifact bytes (`subject[].digest.sha256`), salted possession digest (`sha256-salted-possession-v1`), and optional salted catalogue commitment (`sha256-salted-catalogue-v1`) | Digests are equal **only** for a sidecar/remote manifest using `c2pa.hash.data` with **no exclusions** ([c2pa-mapping.md §4.1](c2pa-mapping.md#41-artifact-digest-versus-hard-binding)) |
| **Soft matching / fingerprints** | `c2pa.soft-binding` (`C1` 16.3.7) for **manifest recovery** via a resolution API (`C2`), returning manifest IDs and optional uncalibrated `similarityScore` (0–100) | Local pairwise catalogue comparison (`spec/catalogue-report.md`) producing closed outcomes (`match`, `no-match`, `abstain`), raw-count fractions, minimum distinct-hash evidence, and UTF-8 byte spans / oriented pixel regions | Semantic gap ([c2pa-mapping.md §2.5](c2pa-mapping.md#25-the-semantic-gap)): soft-binding hits are never Traceweave `match` verdicts, and `similarityScore` is forbidden in Traceweave records |
| **Signing & trust** | X.509 chain in `x5chain` with `c2pa-kp-claimSigning` EKU (`C1` 13.4–13.5), evaluated against the C2PA Trust List or user anchors (`well-formed`, `valid`, `trusted`) | Raw 32-byte Ed25519 keys identified by full `SHA-256` (never 64-bit `keyid` hint), evaluated under local `trust-policy.md` (`trustedKeys`, `recoveryKeys`, two-pass `keyEvents`) | Completely separate identity and trust models; verifier must evaluate and report them independently |
| **Time evidence** | Optional RFC 3161 `sigTst2` countersigning the COSE claim signature (`C1` 10.3.2.5) | Quorum of independent anchors (recommended: two unrelated RFC 3161 TSAs + OpenTimestamps with `quorum = 2`) countersigning raw decoded DSSE signature bytes (`registration-record.md §6`) | Non-interchangeable targets; each protocol verifies its own time evidence against its own roots and revocation data |
| **Privacy & disclosure** | Embedded manifests are public wherever the asset travels; redaction occurs only on ingredient creation (`C1` 8.8) | Private by default: only signature digests leave the machine at registration time; `nonce`, `possession`, and `catalogue` stay local until explicit disclosure (`registration-record.md §5`) | Embedded manifests must never carry private Traceweave fields (`nonce`, `possession`, `catalogue`, fingerprints) |

### 2.2 Metadata stripping versus detached verification

A central reason C2PA and Traceweave are complementary rather than redundant is their behavior when an asset is redistributed through real-world channels:

1. **Where embedded C2PA manifests break:**
   - **Metadata stripping and re-encoding:** Social platforms, messaging apps, CDN optimizers, screenshot tools, and format converters routinely strip JUMBF boxes or re-encode pixels/text. Once stripped, the embedded manifest is gone; if re-encoded with the manifest left intact, the hard binding (`c2pa.hash.data` / `c2pa.hash.boxes`) fails validation.
   - **Structured and unstructured text edits:** In source code (`C1` A.9), removing or moving the manifest comment block breaks the embedded manifest and shifts byte offsets; in unstructured text (`C1` A.8), NFC normalization means the hard binding does not even hash the raw stored bytes.
   - **Soft-binding recovery requires infrastructure:** Recovering a stripped manifest in C2PA depends on a reachable Soft Binding Resolution API (`C2`) holding the manifest and matching a registered algorithm (`C4`). That introduces operator trust, availability, and query-leakage risks ([resolver-threat-model.md](resolver-threat-model.md)).
2. **Where Traceweave's detached model operates:**
   - **Exact-byte registration (`traceweave-registration-draft-5`):** Because the registration bundle is stored detached from the asset, stripping metadata from a distributed copy never damages the registrant's stored bundle or original bytes. If an exact byte-for-byte copy is presented, the detached registration verifies offline with zero network calls.
   - **Extracted fingerprint catalogues (`spec/catalogue-report.md`):** When a distributed copy has been stripped, reformatted, cropped, or embedded as a fragment in a larger host, exact-byte digests fail in both systems. Traceweave's local catalogue comparison can still localize candidate overlap between the registrant's committed catalogue and the modified copy—while explicitly reporting exact-digest mismatch and comparison results as separate outcomes ([core.md](../../spec/core.md#interpretation), [attestations.md](../../spec/attestations.md#in-toto-and-dsse)). A soft match never repairs a failed exact digest.
   - **Boundary on marks:** Per the `e-img-m-2` finding ([ROADMAP.md](../../ROADMAP.md#core-tracks)), embedded image marks are finding aids only (keyless copy and residual transplant succeeded in synthetic tests), not evidence of origin. Evidence of prior existence comes from the signed, timestamped registration record.

### 2.3 Threat model for C2PA–Traceweave coexistence

| ID | Threat | Attack / failure vector | Control in this design | Residual risk |
| --- | --- | --- | --- | --- |
| **T-C1** | **Hard-binding / exact-byte identity conflation** | Treating a C2PA `c2pa.hash.data` with `exclusions` (embedded manifest or A.9 comment block), a `c2pa.hash.boxes` digest, or an A.8 NFC-normalized hash as equal to Traceweave `subject[].digest.sha256` | Require an explicit closed `relation` (`same-bytes`, `bytes-minus-exclusions`, `derived-copy`, or future `found-by-soft-binding`; Stage 1 excludes `found-by-soft-binding` under D11). Reject `same-bytes` whenever `exclusions` is non-empty, the binding is not `c2pa.hash.data`, or digests differ (`identity-conflation`) | Two different assets with exclusions could share excluded-range digests if a producer mis-specifies exclusion ranges; verifier must run full C2PA hard-binding check |
| **T-C2** | **Trust-store conflation / privilege escalation** | Using a valid C2PA Trust List X.509 chain to mark a Traceweave registration `trusted`, or trusting a C2PA manifest because its assertion cites a trusted Traceweave key | Strictly separate trust configurations and output blocks. C2PA anchors never enter `trust-policy.md`; Traceweave keys never satisfy C2PA `signingCredential.trusted` (`trust-store-conflation`) | Downstream UIs outside Traceweave could still mis-display separate outputs unless they enforce §11 rendering rules |
| **T-C3** | **Timestamp cross-binding replay (`sigTst2` vs DSSE)** | Supplying a Traceweave RFC 3161 token (which stamps raw DSSE signature bytes) as C2PA `sigTst2`, or claiming a C2PA `sigTst2` (which stamps COSE claim signature bytes) bounds a Traceweave registration | Reject any cross-protocol timestamp reuse (`evidence-wrong-target`). Each protocol computes its own imprint over its own signature bytes and reports time bounds independently | Users may still see two different timestamps (C2PA `sigTst2` vs Traceweave `notAfterQuorum`) and need clear rendering text explaining that neither is a creation time |
| **T-C4** | **Attribution laundering** | Placing `org.traceweave.registration-link` or `org.traceweave.comparison-report` in C2PA `created_assertions` when the C2PA manifest signer is not the Traceweave registrant or report producer | Default to `gathered_assertions` (`C1` 10.2.2). Reject `created_assertions` unless the fixture/adapter explicitly declares and verifies signer-equals-registrant (`attribution`) | C2PA validators do not verify Traceweave signatures, so an attacker can place a real registrant's `tw1-` / `statementSha256` inside `gathered_assertions` of an unrelated manifest; verifier must check `subjectSha256` and report cross-reference consistency explicitly |
| **T-C5** | **Private-material leakage into public manifests** | Embedding `predicate.nonce`, `possession`, `catalogue` commitment/opening, raw fingerprints, or private comparison reports inside an embedded C2PA manifest | Forbid `nonce`, `possession`, `catalogue`, `fingerprints`, `tokens`, and `catalogueBytes` in any C2PA assertion (`forbidden-field`). Keep Option A cross-references detached and private by default; treat Option B as an explicit public-disclosure act | Publishing even `statementSha256` and `tw1-` in Option B reveals that a Traceweave registration exists and links the manifest to that registration once disclosed (`registration-record.md §5`) |
| **T-C6** | **Short-reference (`tw1-`) equivocation** | Linking a manifest using only the 130-bit `tw1-` text reference, exposing a `2^65` birthday collision margin between two statements ([registration-record.md §9.1](../../spec/registration-record.md#91-text-reference-normative-frozen-2026-11-24)) | Require **both** full 256-bit `statementSha256` and `textReference` (`tw1-`) in every cross-reference and custom assertion, and verify that `tw1-` derives from `statementSha256` (`reference-check`, `reference-mismatch`) | None beyond SHA-256 collision resistance |
| **T-C7** | **Soft-binding / `similarityScore` laundering** | Importing a C2PA soft-binding lookup hit or `similarityScore` (0–100) as a Traceweave comparison `match` or exact-digest verification | Forbid `similarityScore`, `score`, and `confidence` in Traceweave records (`forbidden-field`); never derive `c2pa.soft-binding` from a registration link or comparison report | External tools may still display C2PA resolution scores beside Traceweave outputs |
| **T-C8** | **AI-use declaration distortion** | Exporting absent `claims.aiUse` or `no-generative-ai` as an IPTC human-creation URI (`digitalCreation` / `humanEdits`), or presenting `claims.aiUse` as Traceweave-verified | Preserve [registration-record.md §4.7](../../spec/registration-record.md#47-self-declared-ai-use-normative-owner-decision-2026-11-24): `no-generative-ai` maps to **no** IPTC term; absent means `not-declared`; `generated`/`modified` remain registrant-declared and unchecked | C2PA consumers reading IPTC `digitalSourceType` from a manifest may not display Traceweave's "did not check" disclaimer |
| **T-C9** | **Network/resolver side-channel during offline verification** | A C2PA adapter fetching remote manifests (`c2pa.external-reference` URL), live OCSP/CRL endpoints, or Soft Binding Resolution APIs during verification | Offline-first verification MUST disable all network I/O; remote URLs are recorded as opaque strings and never fetched (`offline-only`). Local trust lists and retained revocation snapshots are required | Offline revocation holds only as of the retained snapshot's `asOf` date ([trust-policy.md §7](../../spec/trust-policy.md#7-revocation-freshness-and-offline-first-evaluation)) |
| **T-C10** | **Single-verdict / authorship over-claiming in UI** | Summarizing a dual C2PA + Traceweave check as "Verified authentic" or "Proven original by creator X" | Enforce [registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4) allow-listed templates, the three fixed non-authorship sentences, and the fixed coexistence notice; reject combined verdicts (`single-verdict`, `authorship-claim`, `claim-wording`) | Third-party UIs that ignore the rendering contract cannot be prevented technically |

---

## 3. Concrete, minimal, fail-closed interop options (C2PA.2)

All three options below are **non-normative proposals**. None modifies `traceweave-registration-draft-5` or `spec/trust-policy.md`. Every option uses strict JSON / CBOR parsing (no duplicate keys, closed key sets, bounded input sizes) and fails closed on any structural, digest, or policy mismatch.

### 3.1 Option A — Detached cross-reference record (recommended first)

**Concept.** Keep the C2PA manifest and the Traceweave registration bundle completely untouched. Introduce a small, detached JSON record (`traceweave-c2pa-crossref-draft-1`, proposed) stored alongside the registration bundle—and optionally signed inside a separate Traceweave DSSE/in-toto statement (generalizing `f3` in [c2pa-mapping.md §1.5](c2pa-mapping.md#15-comparison-report--in-toto-statement-referencing-a-manifest-fixture-f3))—that binds the Traceweave registration digest to the C2PA manifest store digest and declares the exact byte relationship.

**Proposed shape (closed object):**

```json
{
  "crossrefVersion": "traceweave-c2pa-crossref-draft-1",
  "c2paVersion": "2.5",
  "registration": {
    "statementSha256": "<64 lowercase hex>",
    "textReference": "tw1-<27 Crockford base32 chars>",
    "subjectSha256": "<64 lowercase hex>"
  },
  "c2paManifest": {
    "manifestId": "urn:c2pa:...",
    "manifestStoreSha256": "<64 lowercase hex>",
    "placement": "sidecar | embedded | remote",
    "hardBinding": {
      "label": "c2pa.hash.data | c2pa.hash.boxes | c2pa.hash.bmff.v3",
      "alg": "sha256 | sha384 | sha512",
      "hash": "<lowercase hex> | null",
      "exclusionsPresent": "boolean | null"
    }
  },
  "relation": "same-bytes | bytes-minus-exclusions | derived-copy"
}
```

*(Note: under the 2026-12-12 D11 owner boundary, `"found-by-soft-binding"` is excluded from Stage 1 Option A and Option C schemas and rendering templates while resolvers remain deferred.)*

**Fail-closed validation rules:**

1. **Strict parsing & closed keys:** Reject duplicate JSON keys, non-finite numbers, nesting > 64, and any unknown key (`crossref-shape`). Reject any forbidden field (`nonce`, `possession`, `catalogue`, `fingerprints`, `similarityScore`, `score`, `confidence`, `verdict`, `authentic`) anywhere in the object (`forbidden-field`).
2. **Registration binding:** `statementSha256` MUST equal the SHA-256 of the **exact decoded DSSE statement payload bytes** (without re-canonicalizing), matching [registration-record.md §9](../../spec/registration-record.md#9-how-a-comparison-report-references-a-registration) and [§9.1](../../spec/registration-record.md#91-text-reference-normative-frozen-2026-11-24) (`statement-digest`); `textReference` MUST pass the frozen §9.1 `tw1-` syntax and Luhn mod 32 check and match the 130-bit prefix of `statementSha256` (`reference-shape`, `reference-check`, `reference-mismatch`); `subjectSha256` MUST match a `subject[].digest.sha256` in that statement (`subject-mismatch`).
3. **Manifest binding:** `manifestStoreSha256` MUST be non-null 64-hex and MUST equal the SHA-256 of the locally supplied serialized JUMBF manifest store bytes (`manifest-digest-mismatch`; proposes a resolution for [c2pa-mapping.md D8](c2pa-mapping.md#6-open-decisions)). `manifestId` MUST match the active manifest URN parsed by the pinned C2PA tool (`manifest-id-mismatch`).
4. **Hard-binding shape & relation invariant:**
   - For `c2pa.hash.data`, `hardBinding.hash` MUST be a non-null lowercase hex digest and `exclusionsPresent` MUST be a boolean (`true` iff the `exclusions` array is non-empty); otherwise reject (`crossref-shape`).
   - For multi-box or Merkle bindings without a single whole-file digest (`c2pa.hash.boxes`, or `c2pa.hash.bmff.v3` when no single top-level digest is defined), `hardBinding.hash` MUST be `null` (an optional future revision may bind the JUMBF assertion hash separately), and `exclusionsPresent` MUST be `null` when exclusion is represented by omitted boxes rather than a byte-range `exclusions` array (or `true` if explicit exclusions are present).
   - If `relation == "same-bytes"`, then `placement` MUST be `"sidecar"` or `"remote"`, `hardBinding.label` MUST be `"c2pa.hash.data"`, `hardBinding.alg` MUST be `"sha256"`, `hardBinding.exclusionsPresent` MUST be `false`, `hardBinding.hash` MUST be non-null 64-hex equal to `registration.subjectSha256`, and the asset MUST NOT use a C2PA A.8 NFC-normalized unstructured-text binding (even with `exclusionsPresent: false`, because A.8 hashes normalized text rather than raw stored bytes); otherwise reject (`identity-conflation`).
   - If `relation == "bytes-minus-exclusions"`, either `hardBinding.label == "c2pa.hash.data"` with `hardBinding.exclusionsPresent == true`, or `placement == "embedded"` with `hardBinding.label` in `{"c2pa.hash.boxes", "c2pa.hash.bmff.v3"}`.
5. **Privacy & zero core dependencies:** The cross-reference file stays local by default. Traceweave's core registration CLI requires no CBOR, JUMBF, or X.509 writer to produce or store it.

### 3.2 Option B — Custom C2PA assertion carrying a Traceweave registration digest

**Concept.** For producers who already create and sign C2PA 2.5 manifests and explicitly choose to publish a pointer to a Traceweave registration, embed the custom CBOR assertion `org.traceweave.registration-link` (building directly on [c2pa-mapping.md §1.8](c2pa-mapping.md#18-m4-registration-record--c2pa-sidecar-custom-assertion-orgtraceweaveregistration-link-fixture-f7) and fixture `f7`) inside a C2PA sidecar (or embedded) manifest.

**Payload fields (closed CBOR map):**

- `statementSha256`: 32-byte `bstr` (SHA-256 of the exact decoded DSSE registration statement payload bytes, without re-canonicalizing; [registration-record.md §9](../../spec/registration-record.md#9-how-a-comparison-report-references-a-registration), [§9.1](../../spec/registration-record.md#91-text-reference-normative-frozen-2026-11-24)).
- `textReference`: `tstr` (frozen `tw1-` Crockford base32 + Luhn mod 32 check character).
- `registrationVersion`: `tstr` (`"traceweave-registration-draft-5"`).
- `predicateType`: `tstr` (`"https://traceweave.org/predicate/registration/draft-5"`).
- `subjectSha256`: 32-byte `bstr` (exact original artifact bytes SHA-256; for multi-subject statements, selects the matching entry in `statement.subject[]`—note the [registration-record.md §4.1](../../spec/registration-record.md#41-subjects) `CD-A2` caveat that disclosing a multi-subject statement exposes every bundled subject digest and filename, so registrants needing per-work selective disclosure should register one work per statement).
- `relation`: `tstr` in `{"same-bytes", "bytes-minus-exclusions", "derived-copy"}`.
- `notShown`: array of `tstr` (`["authorship", "originality", "first-creation", "ownership", "permission"]`).
- Optional `claimedCreatedAt`: CBOR `tdate` (tag 0), carried only when `claims.createdAt` is present in the statement; never treated as `sigTst2`.

**Ordering and non-circularity invariant:** There is no hash circularity in Option A or Option B provided the Traceweave registration is finalized over the original pre-manifest artifact bytes before constructing the C2PA manifest (or a sidecar manifest is created alongside the unchanged original bytes).

**Fail-closed rules and security boundaries:**

1. **Attribution placement:** MUST be placed in `gathered_assertions` (`C1` 10.2.2) unless the C2PA manifest signer is explicitly attested as the Traceweave registrant (`attribution`). Placing it in `created_assertions` when the signer is not the registrant is rejected.
2. **Hard-binding consistency:** When `relation == "same-bytes"`, the manifest MUST be a sidecar manifest with `c2pa.hash.data` having **no `exclusions`** and `hash == subjectSha256` (`identity-conflation`). Embedded manifests modifying the file bytes MUST use `bytes-minus-exclusions` (or `derived-copy` if transcoded).
3. **Private-field exclusion:** `predicate.nonce`, `possession`, `catalogue`, raw fingerprints, and `timeEvidence` MUST NEVER appear in `org.traceweave.registration-link` (`forbidden-field`). A Traceweave registration link MUST NEVER be emitted as or used to derive a `c2pa.soft-binding` assertion (`soft-as-hard`).
4. **C2PA validator expectation:** Because `org.traceweave.registration-link` is an entity-specific custom assertion (`C1` 8.2.1), standard C2PA validators hash-check it as part of the claim but do **not** interpret or verify the Traceweave registration (`C1` 5.1, 11.5.3.1). Integrity of the pointer is not verification of the registration.
5. **Namespace status:** `org.traceweave.registration-link` uses the project-owned `traceweave.org` reverse-domain namespace, and remains a **proposed, unregistered identifier** until the owner decides on publication (D3).

### 3.3 Option C — Verify-only dual-receipt presentation

**Concept.** A read-only verification and presentation adapter takes (i) an optional artifact file, (ii) a Traceweave registration bundle + verifier-local `trust-policy.md` policy, (iii) a C2PA manifest (embedded or sidecar) + separate local C2PA trust-list / validation configuration, and (iv) an optional Option A cross-reference record (or an Option B `org.traceweave.registration-link` inside the manifest). It runs both verifiers **independently and offline**, checks cross-reference consistency if a link is present, and emits a structured **dual-receipt** JSON result plus allow-listed §11 user-facing lines.

**Disjoint trust-store and output structure:**

```json
{
  "dualReceiptVersion": "traceweave-c2pa-dual-receipt-draft-1",
  "traceweaveRegistration": {
    "policySha256": "<64 hex of local trust-policy.md JSON>",
    "result": "<exact traceweave-registration-verification-draft-5 object>"
  },
  "c2paManifest": {
    "present": true,
    "tool": {"name": "c2pa-rs", "version": "<pinned>", "commit": "<40 hex>"},
    "validatorSpecVersion": "<reported by tool, e.g. 2.4.0>",
    "trustConfigSha256": "<64 hex of local C2PA trust-list/config snapshot> | null",
    "trustSnapshotAsOf": "<YYYY-MM-DDTHH:MM:SSZ | null>",
    "revocationDataAsOf": "<YYYY-MM-DDTHH:MM:SSZ | null>",
    "validationState": {
      "wellFormed": true,
      "valid": true,
      "trusted": false
    },
    "manifestId": "urn:c2pa:...",
    "manifestStoreSha256": "<64 hex>",
    "hardBindingOutcome": "match-exact-bytes | excluded-range-match | normalized-text-match | mismatch | not-supplied",
    "sigTst2": {"present": true, "status": "valid | invalid | untrusted-root | absent", "genTime": "<YYYY-MM-DDTHH:MM:SSZ | null>"},
    "statusCodes": ["..."]
  },
  "crossReference": {
    "source": "detached-crossref | c2pa-custom-assertion | none",
    "status": "consistent | divergent | unlinked",
    "relation": "same-bytes | bytes-minus-exclusions | derived-copy | null",
    "divergences": []
  },
  "notShown": ["authorship", "originality", "first-creation", "ownership", "permission"]
}
```

`validatorSpecVersion` MUST report the C2PA validator version actually declared by the pinned tool (for example, `"2.4.0"` for `c2pa-rs` `c2pa-v0.92.2`, which declares `C2PA_VALIDATOR_VERSION = "2.4.0"` in `sdk/src/spec_versions.rs`). No dual-receipt field or user-facing rendering line may claim C2PA 2.5 validation unless the pinned tool declares and passes 2.5 validation (C2PA.3).

For `hardBindingOutcome`, `"match-exact-bytes"` is allowed **only** for a sidecar/remote `c2pa.hash.data` binding with no `exclusions` on a non-A.8 asset (matching §3.1 rule 4 and T-C1); `"excluded-range-match"` covers `c2pa.hash.data` with non-empty `exclusions`, `c2pa.hash.boxes`, and `c2pa.hash.bmff.v3`; `"normalized-text-match"` covers C2PA A.8 NFC-normalized unstructured text. For `sigTst2.status`, offline failure states (`expired`, `revoked`, `no-revocation-data`) map to `"invalid"` unless expanded when Option C fixtures are built, and `genTime` is never displayed unless `status == "valid"`. Under the 2026-12-12 D11 boundary, Stage 1 `crossReference.relation` excludes `"found-by-soft-binding"`.

When no C2PA manifest is present (for example, a stripped asset as in `rt-stripped-asset`), `c2paManifest` uses the explicit absent shape: `present: false`, `validationState: null`, `manifestId: null`, `manifestStoreSha256: null`, `hardBindingOutcome: "not-supplied"`, `sigTst2: {"present": false, "status": "absent", "genTime": null}`, and `statusCodes: []` (while retaining `tool`, `validatorSpecVersion`, `trustConfigSha256`, `trustSnapshotAsOf`, and `revocationDataAsOf`). When a manifest store is present but corrupted or unreadable (`present: true`, `validationState.wellFormed: false`), `manifestId` MAY be `null`, `validationState.valid` and `validationState.trusted` MUST be `false`, `manifestStoreSha256` records the SHA-256 of the supplied manifest store bytes, and `sigTst2` reports `{"present": false, "status": "absent", "genTime": null}`.

**Strict separation invariants:**

- **No combined verdict:** Top-level fields such as `overallStatus`, `authentic`, `verified`, or `trustLevel` are forbidden (`single-verdict`).
- **Separate failure domains:** If the C2PA manifest is stripped, malformed, or untrusted (`trusted: false`), `traceweaveRegistration.result` is still computed and reported identically to a standalone Traceweave run. Conversely, a `trusted: true` C2PA manifest never alters any Traceweave signature trust, time quorum, or digest outcome.
- **Disjoint trust inputs:** The adapter MUST reject any configuration that attempts to pass a C2PA trust-list PEM bundle into Traceweave `trustedKeys`/`timeRoots` or pass Traceweave Ed25519 keys into C2PA trust anchors (`trust-store-conflation`).
- **Independent revocation freshness:** Traceweave reports `revocationDataAsOf` per time root ([trust-policy.md §7](../../spec/trust-policy.md#7-revocation-freshness-and-offline-first-evaluation)); C2PA reports its own offline OCSP/CRL or trust-list snapshot date. Neither freshness date stands in for the other.

**Proposed §11 rendering notices (non-normative until Option C fixtures pass REG.4 review):**

When presenting a dual receipt to a person (Stage 1: Option A + Option C), the renderer MUST emit three strictly ordered sections (never interleaving C2PA lines with Traceweave signature, witness, CI, or time-source lines, and never merging C2PA `c2pa.actions` or IPTC `digitalSourceType` into Traceweave's §4.7 `claims.aiUse` lines per T-C8):

1. **Traceweave registration section (unchanged from [registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4)):**
   - All applicable standard Traceweave allow-list lines (`Simulated: time evidence is placeholder only.` first if `simulated: true`, 128-bit key prefixes, per-signature bounds, §4.7 `aiUse` lines + `Traceweave did not check this declaration.`, and any §19 witness or CI.6 lines).
   - The three mandatory fixed Traceweave sentences unchanged:
     > It does not show who created the content, that it is original, that the registrant was first to create it, who owns it, or that its use is permitted.
     > First to register is not first to create.
     > Comparing the times of two registrations does not show which was made first.
   - When the Traceweave registration is agent-made (§19.5) or CI-bound (CI.6), the corresponding conditional fixed sentence remains mandatory unchanged:
     - §19.5 agent sentence: `A registration made by or through an agent shows which key signed it and, for a hosted witness, which authenticated caller presented the digest; it does not show whether a person or an agent created the content, or on whose behalf.`
     - CI.6 sentence: `A CI identity names a workflow run, not a person who wrote the content; a signing time is not a creation time.`

2. **Separate C2PA manifest section (strictly after the Traceweave section; never interleaved):**
   - When `c2paManifest.present` is `true` and `validationState.wellFormed` is `true`:
     - `C2PA manifest <manifestId> (manifest store SHA-256 <first 8 hex>…<last 4 hex>): structure well-formed; signature and hashes <valid/not valid>; signer <trusted/not trusted> under your C2PA trust list.`
     - `C2PA trust and revocation check: offline against local snapshot as of <YYYY-MM-DDTHH:MM:SSZ>; separate from Traceweave revocation data.` *(when a local C2PA trust list/snapshot is supplied)* — or `C2PA trust list: none supplied (signer trust not evaluated).` *(when no local C2PA trust list is supplied)*.
     - `C2PA file hash (hard binding): <matches exact file bytes (sidecar, no exclusions) / matches file bytes outside embedded C2PA manifest / matches normalized text (not raw file bytes) / does not match the file you supplied / not checked, because no file was supplied>.`
     - `C2PA signing-claim time-stamp (sigTst2): valid (<YYYY-MM-DDTHH:MM:SSZ>); separate from Traceweave time evidence and not a creation time.` *(when `sigTst2.status == "valid"`)*
     - `C2PA signing-claim time-stamp (sigTst2): signing authority not trusted under your C2PA trust list; not counted and separate from Traceweave time evidence.` *(when `sigTst2.status == "untrusted-root"`; `genTime` omitted)*
     - `C2PA signing-claim time-stamp (sigTst2): invalid; not counted and separate from Traceweave time evidence.` *(when `sigTst2.status == "invalid"`; `genTime` omitted)*
     - `C2PA signing-claim time-stamp (sigTst2): absent.` *(when `sigTst2.present == false`)*
   - When `c2paManifest.present` is `true` and `validationState.wellFormed` is `false`:
     - `C2PA manifest (manifest store SHA-256 <first 8 hex>…<last 4 hex>): malformed or unreadable; not verified.`
   - When `c2paManifest.present` is `false`:
     - `C2PA manifest: none present.`
   - Cross-reference line (Stage 1 Option A, always shown; explicitly names the detached source to mitigate T-C4):
     - `Detached cross-reference between C2PA manifest and Traceweave registration: consistent (exact same file bytes).` *(for `same-bytes`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: consistent (file bytes outside embedded C2PA manifest).` *(for `bytes-minus-exclusions`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: consistent (declared derived copy; file bytes differ).` *(for `derived-copy`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: inconsistent with the supplied cross-reference.` *(for `divergent`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: none supplied.` *(for `unlinked`)*
     - *(Stage 1 excludes `found-by-soft-binding` while D11 remains at "no resolver"; if ever added later, it must never be labeled `consistent` without explicitly stating that it is a C2PA soft-binding lookup pointer and not a Traceweave comparison match. When Stage 2 Option B `c2pa-custom-assertion` is later reviewed, it requires a distinct template stating that the link came from an assertion inside the C2PA manifest and does not establish that the C2PA signer is the Traceweave registrant.)*

3. **Mandatory fixed coexistence notice (required whenever any C2PA line is shown or `context` is `"c2pa-dual-receipt"`; omission rejected as `notice-missing`):**
   > C2PA manifest verification and Traceweave registration verification use separate trust policies; neither establishes the other, and neither is a Traceweave content-comparison result.
   > A C2PA manifest records only what its signer asserted; neither a C2PA manifest nor a Traceweave registration shows who created the content, that it is original, that anyone was first to create it, who owns it, or that its use is permitted, and comparing their times does not show which was made first.

**REG.4 checker contract (required before Option C templates join [registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4)):**

1. **Anchored slot regexes (`^...\Z`):** Every template line MUST anchor strictly with `^...\Z` (rejecting trailing newlines and free-text injection). Slot grammars: `<manifestId>` matches `^urn:(c2pa|uuid):[A-Za-z0-9._:-]{1,128}\Z`; `<first 8 hex>…<last 4 hex>` matches `[0-9a-f]{8}…[0-9a-f]{4}`; `<YYYY-MM-DDTHH:MM:SSZ>` matches a valid UTC RFC 3339 timestamp with `Z` suffix.
2. **Explicit context trigger:** Renderings MUST support `context: "c2pa-dual-receipt"`, so omitting C2PA lines or either sentence of the mandatory fixed coexistence notice fails closed with `notice-missing` even if a renderer drops the entire C2PA section.
3. **Non-interleaving enforcement:** The checker MUST verify that every C2PA line appears strictly after the Traceweave registration lines and all applicable Traceweave fixed sentences (never interleaved with Traceweave signature, witness, CI, or time-source lines).
4. **Error-code registration:** Any line outside the allow-list is rejected (`rendering-unlisted-line`), and any forbidden compatibility, authorship, ordering, or AI-origin wording is rejected (`claim-wording`, `authorship-claim`, `ordering-claim`, `ai-origin-claim`). Because `claim-wording` is currently enforced only in `research/drafts/c2pa-fixtures/check_fixtures.py`, it MUST be added to `test-vectors/registration/check_registration.py`'s `CODES` list alongside `authorship-claim`, `ordering-claim`, `ai-origin-claim`, `notice-missing`, and `rendering-unlisted-line` when Option C fixtures are introduced.

### 3.4 Privacy and offline constraints

Across all three options:

- **Zero network I/O during verification:** Both the Traceweave verifier and the pinned C2PA tool MUST run with network access denied (matching `scripts/offline` and `WEB.2`). Live OCSP/CRL fetches, remote trust-list downloads, remote manifest fetches (`c2pa.external-reference` URLs), and Soft Binding Resolution API calls (`C2`) MUST be disabled and refused.
- **No content or private-key leakage:** Option A and Option C operate purely on local files and local trust snapshots. Option B embeds only public registration digests (`statementSha256`, `tw1-`, `subjectSha256`), never `nonce`, `possession`, `catalogue`, or fingerprints.
- **Bounded work:** Enforce the existing [registration-record.md §10](../../spec/registration-record.md#10-verification-procedure) input size and nesting caps for Traceweave objects, and enforce explicit byte-size caps on serialized C2PA manifest stores and trust-list snapshots before parsing.

### 3.5 Comparison and recommended sequence

| Criterion | Option A (Detached cross-ref) | Option B (`org.traceweave.registration-link` assertion) | Option C (Verify-only dual receipt) |
| --- | --- | --- | --- |
| **Changes `traceweave-registration-draft-5`?** | No | No | No |
| **Requires CBOR/JUMBF/X.509 writer?** | No (read-only manifest hash + ID) | Yes (C2PA manifest signer) | No (read-only C2PA validator) |
| **Survives platform metadata stripping?** | Yes (detached from asset) | No if embedded; yes only if sidecar kept | Yes (reports C2PA absent/invalid while Traceweave still verifies) |
| **Privacy by default** | Private until disclosed | Public wherever manifest travels | Local verification only |
| **Trust-store isolation** | Complete | Complete (C2PA validates hash only) | Complete (enforced by disjoint blocks + §11 notice) |
| **Recommended staging** | **Stage 1 (implement with Option C)** | **Stage 2 (opt-in export for C2PA signers)** | **Stage 1 (implement with Option A)** |

**Recommendation:** Adopt **Option A + Option C first** (detached cross-reference + verify-only dual-receipt presentation), because together they require no C2PA signing infrastructure, preserve Traceweave's private-by-default and stripping-resilient posture, and keep trust stores cleanly separated. Treat **Option B** (`org.traceweave.registration-link` in sidecar manifests) as an opt-in export path for parties that already operate C2PA signing certificates, exercised in `C2PA.2` round-trip fixtures once a pinned C2PA tool is approved.

---

## 4. Test-vector and verification requirements (C2PA.2)

Implementing any option above for `C2PA.2` requires real serialized CBOR/JUMBF/COSE artifacts produced and read by a pinned open-source C2PA tool, not hand-written diagnostic JSON. All seven prerequisites of [c2pa-mapping.md §7](c2pa-mapping.md#7-before-any-compatible-or-interoperable-wording) apply before any bounded interoperability statement can be made.

### 4.1 Pinned tool and offline harness

1. **Tool pin (D7):** Record exact upstream repository, tag, Git commit id, licence recheck (e.g. `c2pa-rs` MIT/Apache-2.0), and local build hashes.
2. **Offline proof:** Run all fixture generation and verification under network denial (`scripts/offline` or `sandbox-exec` deny-network) with a failing network probe recorded first.
3. **Test-only credentials:** Sign C2PA test fixtures exclusively with a clearly labelled, test-only self-signed X.509 CA carrying `c2pa-kp-claimSigning`, stored in a test-only C2PA trust config and never mixed with production trust lists or Traceweave `trust-policy.md`.

### 4.2 Required positive round-trip fixtures

| Vector ID (proposed) | Option | Scenario | Required check |
| --- | --- | --- | --- |
| `rt-sidecar-reg-link` | B + C | Sidecar C2PA manifest (validated at the pinned tool's declared `validatorSpecVersion`; C2PA 2.5 once confirmed) with `c2pa.hash.data` (no exclusions) + `org.traceweave.registration-link` in `gathered_assertions`, signed by test C2PA CA, paired with `traceweave-registration-draft-5` bundle | Pinned C2PA tool validates manifest (`wellFormed`, `valid`, `trusted` under test C2PA CA) and reports its declared `validatorSpecVersion`; Traceweave adapter recovers all mapped fields, verifies `tw1-` and `statementSha256`, and produces identical RFC 8785 dual-receipt bytes across two runs |
| `rt-embedded-crossref` | A + C | Embedded C2PA JPEG/PNG manifest (validated at the pinned tool's declared `validatorSpecVersion`; `c2pa.hash.boxes` with `hardBinding.hash: null` and `exclusionsPresent: null`, or `c2pa.hash.data` with `exclusionsPresent: true`) paired with detached Option A cross-reference (`relation: "bytes-minus-exclusions"`) and Traceweave registration over original pre-embed bytes | Both verifiers succeed independently under their own trust configs; `validatorSpecVersion` matches the pinned tool; `manifestStoreSha256` binds the serialized JUMBF store; `crossReference.status == "consistent"` |
| `rt-stripped-asset` | A + C | Asset whose embedded C2PA manifest was stripped (or corrupted) while original bytes and Traceweave registration bundle remain | C2PA block reports `present: false` (rendered as `C2PA manifest: none present.`) or `present: true` with `validationState.wellFormed: false` (rendered as `C2PA manifest (manifest store SHA-256 <first 8 hex>…<last 4 hex>): malformed or unreadable; not verified.`); Traceweave registration block still verifies byte-identically to standalone verification; no failure bleed across blocks |
| `rt-report-intoto-ref` | A (`f3`) | Traceweave comparison report in an in-toto/DSSE statement referencing a real serialized C2PA manifest store with non-null `manifestStoreSha256` | Adapter verifies `bodySha256`, `manifestStoreSha256`, and `relation` without modifying the report body |
| `rt-untrusted-c2pa-trusted-tw` | C | C2PA manifest signed by an unlisted test CA (`trusted: false`) paired with a Traceweave registration signed by a policy-trusted Ed25519 key (`trusted`) | Dual receipt reports C2PA `trusted: false` and Traceweave `trusted` separately; §11 rendering includes the two-sentence fixed coexistence notice |

### 4.3 Required negative (fail-closed) fixtures

Every proposed failure code below MUST have at least one negative fixture that fails with that exact code, plus a wrong-implementation self-test confirming that a relaxed verifier is caught:

| Failure code (proposed) | Negative fixture condition |
| --- | --- |
| `crossref-shape` | Duplicate JSON keys, unknown keys, non-finite numbers, nesting > 64, or invalid `hardBinding.hash` / `exclusionsPresent` nullability for the binding label in Option A |
| `statement-digest` | `statementSha256` does not equal SHA-256 of the exact decoded DSSE statement payload bytes |
| `subject-mismatch` | `subjectSha256` does not match any `subject[].digest.sha256` in the referenced registration statement |
| `identity-conflation` | `relation: "same-bytes"` paired with non-empty `exclusions`, `c2pa.hash.boxes`, C2PA A.8 NFC-normalized unstructured text, or mismatched `subjectSha256` |
| `manifest-digest-mismatch` | Option A `manifestStoreSha256` altered by 1 bit from serialized JUMBF store bytes |
| `manifest-id-mismatch` | Option A `manifestId` differs from active manifest URN in the serialized store |
| `reference-shape` / `reference-check` / `reference-mismatch` | Malformed `tw1-` syntax/case/look-alike, corrupted Luhn mod 32 check character, or `tw1-` derived from a different `statementSha256` |
| `attribution` | `org.traceweave.registration-link` placed in `created_assertions` without verified registrant-signer match |
| `forbidden-field` | Private Traceweave field (`nonce`, `possession`, `catalogue`, `fingerprints`) or `similarityScore` present in cross-reference or C2PA custom assertion |
| `soft-as-hard` | Deriving `c2pa.soft-binding` from a registration link, or treating a soft binding as a hard binding |
| `trust-store-conflation` | C2PA CA certificate placed in Traceweave `trustedKeys`/`timeRoots`, or Traceweave Ed25519 key used to satisfy C2PA trust |
| `evidence-wrong-target` | Traceweave RFC 3161 token over DSSE signature supplied as C2PA `sigTst2`, or C2PA `sigTst2` supplied as Traceweave time evidence |
| `single-verdict` | Dual-receipt JSON carrying a combined top-level `authentic` / `verified` / `overallStatus` field |
| `notice-missing` / `rendering-unlisted-line` | Dual-receipt rendering (`context: "c2pa-dual-receipt"`) omitting any of the three fixed §11 sentences, an applicable §19.5 / CI.6 fixed sentence, the C2PA section, or either sentence of the fixed coexistence notice; interleaving C2PA lines into the Traceweave section; injecting invalid slot syntax (e.g. malformed or >128-char `<manifestId>`, trailing newline, or `genTime` on invalid/untrusted `sigTst2`); or adding an unlisted line |
| `claim-wording` | Any fixture description or rendering containing forbidden compatibility-claim words ("C2PA-compatible", "supports C2PA", "works with Content Credentials", etc.) or claiming C2PA 2.5 validation when the pinned tool declares an earlier `validatorSpecVersion`; `claim-wording` must be added to `check_registration.py` `CODES` when Option C fixtures are introduced |
| `offline-only` | Manifest carrying a remote `c2pa.external-reference` URL where the adapter attempts network resolution instead of refusing or recording it unfetched |

### 4.4 Independent reproducibility and drift checks

- **Deterministic canonical output:** Two independent runs (and, once implemented in Go/Rust, two implementations) MUST produce byte-identical RFC 8785 canonical JSON for Option A validation and Option C dual-receipt results.
- **Mapping-document drift:** Preserve the existing `check_fixtures.py` invariant that every rule pointer in `mapping-rules.json` is documented and every committed source file digest matches.
- **Bounded wording after passing:** Even after all positive and negative round-trip fixtures pass under non-author review, any public statement remains bounded to the exact pinned tool, version, C2PA version, assertion labels, and fixture set—never an unqualified compatibility claim ([c2pa-mapping.md §7](c2pa-mapping.md#7-before-any-compatible-or-interoperable-wording)).

---

## 5. Owner decisions

**Decided 2026-12-12:** the owner accepted every recommendation below; the decisions are recorded in the [roadmap](../../ROADMAP.md#owner-decisions-2026-12-12-c2pa) and summarised after the table. The table keeps the options as they were put to the owner. Before that date, the following decisions were required from the project owner before any tool download, implementation, or identifier publication proceeded. Cross-references (`D1`, `D3`, `D7`, `D10`) align with [c2pa-mapping.md §6](c2pa-mapping.md#6-open-decisions).

| ID | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| **C2PA-OD-1 (D1)** | C2PA specification version pin | Pin **C2PA 2.5** (current mapping and fixtures); or pin **C2PA 2.4** | Pin **C2PA 2.5**, verifying that the selected tool supports 2.5 before freezing fixtures |
| **C2PA-OD-2** | Interop option scope and sequence | **(a)** Option A (detached cross-ref) + Option C (verify-only dual receipt) first, Option B (`org.traceweave.registration-link`) opt-in second; **(b)** Option A + C only (no C2PA manifest writing); **(c)** Option B only | **(a)** Option A + C first, with Option B as an opt-in sidecar export path |
| **C2PA-OD-3 (D7)** | Pinned open-source C2PA tool download and build | Approve downloading and building `c2pa-rs` (recheck MIT/Apache-2.0 licence at pinned tag) project-locally under the offline harness; choose `c2pa-python` or `c2patool`; or decline tool download | Approve `c2pa-rs` at a pinned tag after licence recheck, built and run offline |
| **C2PA-OD-4 (D10)** | Round-trip acceptance wording | Keep literal lossless round-trip wording; or adopt bounded wording: every mapped field survives round-trip in both directions, and every lossy, opaque, unmapped, or conflicting field is explicitly declared | Adopt the bounded wording (lossless round-trip is impossible for soft bindings and stripped metadata) |
| **C2PA-OD-5 (D3)** | `org.traceweave.*` identifier naming and publication | Keep `org.traceweave.registration-link` and `org.traceweave.comparison-report` as proposed local identifiers only; or fix names and publish documentation under `traceweave.org` | Keep as proposed local identifiers until round-trip fixtures pass and are reviewed |
| **C2PA-OD-6** | §11 dual-receipt rendering templates | Approve the proposed C2PA summary lines and fixed coexistence notice (§3.3) for inclusion in a future §11 review; or require revised wording | Approve for independent wording review alongside Option C fixtures |

**Owner decisions, 2026-12-12** (exact choices):

- **C2PA-OD-1 (D1):** pin **C2PA 2.5**. Support for 2.5 in the pinned tool is not yet confirmed: c2pa-rs at `c2pa-v0.92.2` declares validator version 2.4.0 (`sdk/src/spec_versions.rs`), so C2PA.1 stays open until 2.5 support is confirmed.
- **C2PA-OD-2:** option **(a)**: Option A and Option C first; Option B later, as an opt-in sidecar export, only once A and C pass.
- **C2PA-OD-3 (D7):** **c2pa-rs at tag `c2pa-v0.92.2`** (commit `d8d5e0ffb0adba8b163b8efdbd06993dbd8e0b6b`), built once and run offline. Licence rechecked at the tag on 2026-12-12: MIT OR Apache-2.0 (`LICENSE-MIT`, `LICENSE-APACHE`, and the `license` field of every workspace crate). Source downloaded; source tarball SHA-256 `01ca6b03c3b1ac51d40c80e82935ffd07ff5fd985b21186fd453b8cab10377b3` (GitHub generates source archives on demand, so commit `d8d5e0ff` is the stable pin and this hash covers only this one download). The tag has no `Cargo.lock`. Not built yet: the build is a heavy job and job 6 of the heavy-job queue. §4.1's build hashes are recorded at the build.
- **C2PA-OD-4 (D10):** the **bounded wording**: every mapped field survives a round trip through the pinned tool and the adapter in both directions, and every lossy, opaque, unmapped or conflicting field is declared.
- **C2PA-OD-5 (D3):** `org.traceweave.registration-link` and `org.traceweave.comparison-report` stay **proposed local identifiers**; nothing is published until the round-trip fixtures pass and are reviewed.
- **C2PA-OD-6:** the §3.3 summary lines and coexistence notice are **approved for independent wording review** alongside the Option C fixtures; they do not ship until that review passes. Independent wording review completed in [c2pa-side-by-side-wording-review.md](../reviews/c2pa-side-by-side-wording-review.md) (2026-12-19); its findings (B1–B4, SF1–SF4, plus the `{1,128}` `<manifestId>` length bound) are applied in §3.3 and §4.3 above, pending Option C fixtures and non-author REG.4 verification.
