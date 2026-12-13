# Producing and checking a draft-5 registration from a pinned commit

Status: **non-normative.** This page is a guide for a consuming tool: software outside this repository that writes or checks `traceweave-registration-draft-5` registrations by pinning one commit of this repository, with no Traceweave release. It adds no requirement. Where it restates a rule, the linked section of the [registration record specification](registration-record.md) governs, and a difference between the two is a mistake on this page.

## 1. Draft status and pinning

Draft-5 is a draft. Its formats may change without notice, and no Traceweave release ships it. A consuming tool therefore:

- **pins a commit:** it records the full 40-hex commit SHA of this repository it was built and checked against, and uses that commit's specification, vectors and checkers, never a branch name;
- **writes that commit into each statement** as `predicate.specCommit` ([§4.5](registration-record.md#45-implementation-provenance-b10));
- **marks its output as draft:** it presents what it writes as a draft-5 registration made against that commit, not as a released or stable Traceweave format;
- **checks the pin** with the vector manifest (§5 below) before relying on the vectors.

Each draft so far has changed every version string, and a draft-5 verifier refuses any other predicate type, "including the types of earlier drafts" ([§4.6](registration-record.md#46-claims-and-the-closed-key-lists)). A statement written against one draft is therefore refused, not misread, by a verifier for another.

## 2. Version strings a draft-5 producer writes

From [§3](registration-record.md#3-objects) and [attestations](attestations.md#in-toto-and-dsse):

| Where | Field | Value |
| --- | --- | --- |
| Statement | `_type` | `https://in-toto.io/Statement/v1` |
| Statement | `predicateType` | `https://traceweave.org/predicate/registration/draft-5` |
| Statement | `predicate.registrationVersion` | `traceweave-registration-draft-5` |
| DSSE envelope | `payloadType` | `application/vnd.in-toto+json` |
| Bundle | `bundleVersion` | `traceweave-registration-bundle-draft-5` |
| Time evidence (if any) | `evidenceVersion` | `traceweave-time-evidence-draft-5` |
| Key event (if any) | `predicateType`; `predicate.eventVersion` | `https://traceweave.org/predicate/key-event/draft-5`; `traceweave-key-event-draft-5` |

A registration needs only the first five. The others appear when the producer attaches time evidence or issues a key event.

## 3. Producing a registration from the published material

Each step names the section that defines it; this page does not restate the rules.

1. **Subjects.** For each file, the SHA-256 of its exact bytes, with a `name` matching the subject-name pattern; one to 64 subjects, no two with the same digest ([§4.1](registration-record.md#41-subjects)).
2. **Nonce.** 32 fresh bytes from the operating system's cryptographic random source for every registration; never all zero, never reused ([§4.2](registration-record.md#42-nonce)).
3. **Possession digests.** One per subject, in subject order ([§4.3](registration-record.md#43-possession-digest); framing in [core](core.md#salted-possession-digest)).
4. **The rest of the predicate.** `contentKind`, `implementation` (the consuming tool's own name, version and build commit), `specCommit` (the pinned commit), optional `catalogue`, and `claims` ([§4.4](registration-record.md#44-catalogue-commitment-optional)–[§4.7](registration-record.md#47-self-declared-ai-use-normative-owner-decision-2026-11-24)). Every object is closed: an unlisted key is refused ([§4.6](registration-record.md#46-claims-and-the-closed-key-lists)). The tool writes `claims.createdAt` only when the registrant states a time; it never fills it from its own clock ([§4.6](registration-record.md#46-claims-and-the-closed-key-lists)).
5. **DSSE envelope.** Sign the pre-authentication encoding of the exact payload bytes with Ed25519 ([attestations](attestations.md#in-toto-and-dsse); the verification rule set is [§10.1](registration-record.md#101-ed25519-verification-rule-set-a4)). Each signature's `keyid` is the first 16 hex digits of the SHA-256 of the raw 32-byte public key; it is a lookup hint, and identity is the full digest ([§8](registration-record.md#8-key-identity-rotation-compromise-and-revocation-f3-b1b3-s1)).
6. **Bundle.** The envelope, `verificationMaterial.publicKeys`, and a `timeEvidence` list, which may be empty ([§3](registration-record.md#3-objects), [§10](registration-record.md#10-verification-procedure) step 1 for the closed shapes and limits). Without time evidence a verifier reports no proved time for the signature ([§11](registration-record.md#11-what-a-registration-does-not-show-required-text-f4): "No proved time for key `<key>`."); time evidence is described in [§6](registration-record.md#6-time-evidence).

The shipped bundles show every step with public test-only keys. Their keys and nonces must never be used for anything real ([fixtures README](../test-vectors/registration/README.md)).

## 4. Checking output

All commands run from the root of a checkout of the pinned commit, with Python 3.11 or newer and the standard library only.

**One bundle the tool wrote:**

```sh
python3 -I -B tools/check_registration_bundle.py path/to/bundle.json --artifact 0=path/to/first-file --artifact 1=path/to/second-file
```

[`tools/check_registration_bundle.py`](../tools/check_registration_bundle.py) runs the reference registration checker's bundle checks on that one file: strict parsing and input limits, the envelope, each Ed25519 signature whose key the bundle lists, the statement, each time evidence's shape and target, and, for each subject given with `--artifact INDEX=PATH`, the subject and possession digests. It exits 0 only when those checks find nothing **and every signature is `valid`**, 1 otherwise, and 2 for a usage error, such as an `--artifact` index with no such subject. `--json` prints the report. It also reports whether the statement fits the narrower in-toto adapter profile (§6.1 below); add `--require-adapter` to fail when it does not.

What it does **not** check, also listed in the report's `notChecked` for each run:

- signer trust, time bounds, key events, and real time evidence against a verifier policy; it never verifies placeholder evidence;
- a signature whose key is not in the bundle. Such a signature is `unknown-key`, an outcome rather than a fault ([§10](registration-record.md#10-verification-procedure) step 2), so the reference checker reports no code for it; this tool fails the bundle instead, because nothing was verified;
- a subject whose bytes were not given with `--artifact`;
- nonce reuse, which shows only across several registrations by the same producer ([§4.2](registration-record.md#42-nonce)).

**The shipped vectors:**

```sh
python3 -I -B test-vectors/registration/check_registration.py
python3 -I -B test-vectors/intoto-adapter/check_intoto_adapter.py
python3 -I -B tools/registration_manifest.py check
```

The first checks every registration fixture, negative and wrong-implementation case ([§18](registration-record.md#18-fixtures-and-checker)); the second the in-toto adapter fixtures; the third that the vector files match the manifest below. The repository's full validator, `tools/validate.py`, runs all three but also needs the pinned development dependencies.

## 5. Vector index

[`test-vectors/registration-vectors.sha256`](../test-vectors/registration-vectors.sha256) lists every file under `test-vectors/registration/` and `test-vectors/intoto-adapter/`, fixtures and checkers alike, with its SHA-256, in the `sha256sum` line format. It is generated by `python3 -I -B tools/registration_manifest.py write`, and `tools/validate.py` fails when it and the files differ. From a checkout of the pinned commit, either of these checks the pin:

```sh
python3 -I -B tools/registration_manifest.py check
shasum -a 256 -c test-vectors/registration-vectors.sha256
```

The files a producer is most likely to compare its output with are below. The same check fails when a row here differs from the manifest.

| Path | SHA-256 | What it shows |
| --- | --- | --- |
| `test-vectors/registration/fixtures/statement.json` | `fcdc55ba3425b0ca29e19d167265e81c1052ba50b379ff054ee37b96b6ea371f` | A draft-5 statement on its own |
| `test-vectors/registration/fixtures/bundle-three-roots.json` | `20785e3df3b5b757b94b1bbe0d3d85ce6a18825359cd4344e2801a0dc597ae2a` | A signed bundle with one subject and placeholder time evidence from three roots |
| `test-vectors/registration/fixtures/bundle-second-work.json` | `add53556490218047ba142606af28021e800f9983c71b6f4b39122da7f25b10b` | A second registration: another work, another nonce |
| `test-vectors/registration/fixtures/bundle-cosigned.json` | `7283ca8415eb435bf0df39a426de762274c04d3a50cae0d09e2f973f9a587516` | The same statement signed by a second key |
| `test-vectors/registration/fixtures/bundle-url-safe.json` | `55ecab956c103ccd856d96fb2dccf85112eb6389a48b82c3d23650b73ff777fe` | URL-safe base64 in the envelope |
| `test-vectors/registration/fixtures/bundle-ai-use-modified.json` | `692a4884027c499d83030d55bf72ed240c64fd7992d88966ae90256f89dc97e4` | A self-declared AI-use claim |
| `test-vectors/registration/fixtures/bundle-real.json` | `ee660d546e1717c1f440277497cf9d42a4fd85d5a92053554750352a7a70ff5a` | Real-format time evidence from test-only services |
| `test-vectors/registration/aux/bundle-content-kind-other.json` | `d19a2961546ef663a6a6bab43790acf951d82574d8736445905181f245bf7565` | A `contentKind` outside the adapter's four values |
| `test-vectors/registration/aux/bundle-claims-empty.json` | `e3f47308a96096dd7c3834df30aa2638a30e7eb3e8a55d5c5012b7e901258775` | Empty `claims`: no stated time |
| `test-vectors/registration/fixtures/key-event-rotation.json` | `1a0a1a70b9f7b6972e06dcc8f0066287bd0e7b769059f42556556984ad7c25a6` | A key event (rotation) |
| `test-vectors/registration/fixtures/verification-result.json` | `e0d3ba9fb39065cadac7622ed030c8cc20d4c6324656e4c163c365151b07ebe7` | A verification result |
| `test-vectors/registration/fixtures/rendering.json` | `791bf864d5282a897f01072a37862ad4e81948f13adffd17e178f00a7a847e55` | A rendering from the §11 allow-list |
| `test-vectors/registration/fixtures/rendering-agent.json` | `f6db86eb3d9fec588fcc6150218bd95ab477234f7bb629ea6f9da38a6696b615` | A rendering of an agent-made registration |
| `test-vectors/registration/negative/neg-nonce-invalid.json` | `fd8777d82cda75dff5a2aa6a7436662b51b6e81f529049a5f67a483287d7693b` | Refused: all-zero nonce |
| `test-vectors/registration/negative/neg-statement-no-nonce.json` | `3a6a61acdb832bc3c1ac80b5292f6c6bed8c6aeb0d74579a369b84557717d0d1` | Refused: no nonce |
| `test-vectors/registration/negative/neg-nonce-reused.json` | `53d1a2d4340cff1c3468bcfa238cd1b746afb3ba2863088d89ef61fdb6c58ed9` | Refused: one nonce in two registrations |
| `test-vectors/registration/negative/neg-content-kind-empty.json` | `4988f717ee350d8f3e568b43df9a72e2c4193e0b6f8cbfda5558da5d2ec399dd` | Refused: empty `contentKind` |
| `test-vectors/registration/negative/neg-subject-name-missing.json` | `01c3fdcc133f38cfb62a378616d7ac3a4d36d1ab1782e8d32ad19c4db2d0741f` | Refused: subject without a name |
| `test-vectors/intoto-adapter/accept/accept-registration-draft5.json` | `90b15a5e39a10638d8b25b13afdec30d4baab5b02e7c0467b72a2d42b2068b62` | Adapter profile: accepted registration |
| `test-vectors/intoto-adapter/accept/accept-registration-ai-use.json` | `1013b281bca22e2d63fa988991e0f90a0bca2305fd33b6cf7ae53cfcab495fa5` | Adapter profile: two subjects, AI-use claim, no catalogue |
| `test-vectors/intoto-adapter/reject/reject-unknown-content-kind.json` | `69a91c1a6982e4079b5e2c5b37a1e84a224af1e8b5c0d831f6cee0c18699f9ff` | Adapter profile: refused `contentKind` |
| `test-vectors/registration/check_registration.py` | `65d3df2d841ae787e8d80df961195133c60f1011cc28a4305631c10163110858` | The registration checker |
| `test-vectors/registration/realformat.py` | `d9465d48b5801899a29925dad03b9d1d215610fceb72f34856c4be63d1ee1a0f` | Its real-format evidence module |
| `test-vectors/intoto-adapter/check_intoto_adapter.py` | `1bf81bf816626a1f9d0e0da9062fc4b81c4d11834a7bfc178196a4403ea24344` | The adapter checker |

## 6. Clarifications (non-normative)

### 6.1 `contentKind`, records made by a tool, and a second subject

**What draft-5 allows.** A record that a tool produces, such as an operations or supervision log, is a file like any other: its exact bytes can be a subject, and `contentKind` can say `other` ([§1](registration-record.md#1-summary): "A registration does not depend on the content's profile"). A statement may carry up to 64 subjects ([§4.1](registration-record.md#41-subjects)), so a second subject, for example a manifest of a git tree, can sit beside the record. Each subject gets its own possession digest, and disclosing the statement discloses every subject's digest and name ([§4.1](registration-record.md#41-subjects), `CD-A2`).

**Two texts, two scopes.** The registration specification says:

> `contentKind` is a non-empty string the registrant chooses; its value is not otherwise checked (`verification-result-content-kind-other`; `neg-content-kind-empty`).

and its checker accepts, for example, `"documentation"` ([`aux/bundle-content-kind-other.json`](../test-vectors/registration/aux/bundle-content-kind-other.json)). The in-toto adapter ([attestations](attestations.md#in-toto-and-dsse)) is described as "a deliberately restricted Traceweave adapter, not a complete validator for arbitrary in-toto statements", and lists for the registration statement:

> `contentKind` in `["text", "source-code", "image", "other"]`

Its checker enforces that list, a restriction added to keep authorship wording out of the field ([review B1](../research/reviews/m4-5-intoto-review.md); `reject-unknown-content-kind`). Neither text is a mistake against the other: the registration specification defines what a draft-5 registration verifier accepts, and the adapter profile is a narrower subset. The adapter also requires `claims.createdAt`, while [§4.6](registration-record.md#46-claims-and-the-closed-key-lists) lets `claims` be empty and forbids a tool to fill in a time the registrant did not state, so a registration without a stated time is valid draft-5 but outside the adapter profile ([`aux/bundle-claims-empty.json`](../test-vectors/registration/aux/bundle-claims-empty.json)). The adapter also refuses authorship wording that draft-5 accepts: it scans every predicate string and subject name for authorship phrases (`authorship-claim`; for example `reject-authorship-smuggling-impl-name` and `-content-kind`), while the registration checker applies its authorship rule to the keys and tool token of `claims.aiUse` (§4.7) and to renderings (§11), and does not scan other statement strings for it. A statement whose `contentKind` is `"authored by Bob"`, or whose implementation name is `"proves authorship"`, is valid draft-5 but outside the adapter profile.

Whether the two should agree is an open question for the owner, recorded as [RD23](registration-record.md#16-open-decisions); this page changes neither text.

**In practice.** A consuming tool that writes `contentKind: "other"` is inside both. Whether it is also inside the adapter profile depends on `claims.createdAt` and on keeping authorship wording out of every string; `tools/check_registration_bundle.py` reports both results.

### 6.2 Key events are not tied to Traceweave's tools

[§8](registration-record.md#8-key-identity-rotation-compromise-and-revocation-f3-b1b3-s1) decides a key event's standing by keys alone, never by the software that made it:

> It is authorized if signed by its target key, or by the successor named in an applied rotation of that key with a smaller E.

So any conforming signer that holds the target key, or an applied successor, may issue `retired`, `rotated` or `compromised` events for it, in the format §8 gives. The same section also says what an event needs before it counts:

> Its **proved time E** is its own quorum bound (§6.4); without one it is `ignored-no-proved-time`.

A key event with no time evidence, or with too few independent sources for the verifier's quorum, changes nothing.

### 6.3 A tool key acting for a person is I0

A key held by a tool or an agent, signing for a person, is identity option I0 of [§7](registration-record.md#7-signer-identity-options): "Whoever holds this key signed it." Nothing about who that is. [§19.5](registration-record.md#195-what-an-agent-made-registration-can-and-cannot-evidence) says why no stronger reading is available:

> A key held by an agent runtime says nothing about the human. A key held by a person but used by their agent says nothing about which of them wrote the bytes.

and the statement has no creator or agent field ([§19.5](registration-record.md#195-what-an-agent-made-registration-can-and-cannot-evidence), "Design choices"). Draft-5 has no identity option for "this tool acted for this person", and this page proposes none.

### 6.4 What a consuming tool shows a person

Every line of text that presents a registration to a person comes from the allow-list of [§11](registration-record.md#11-what-a-registration-does-not-show-required-text-f4), filled from a verification result, and the text includes §11's three fixed sentences, among them "First to register is not first to create." A registration made by or through an agent also needs the [§19.5](registration-record.md#195-what-an-agent-made-registration-can-and-cannot-evidence) sentence. [`fixtures/rendering.json`](../test-vectors/registration/fixtures/rendering.json) and [`fixtures/rendering-agent.json`](../test-vectors/registration/fixtures/rendering-agent.json) are complete examples.
