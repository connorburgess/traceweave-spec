# A2A signed Agent Card test vectors (proposed)

Schema and offline verification test vectors for the proposed A2A v1.0 signed Agent Card profile ([`schemas/a2a-card-signature.schema.json`](../../schemas/a2a-card-signature.schema.json)), accompanying the design proposal in [`research/drafts/a2a-evidence-adapter-design.md`](../../research/drafts/a2a-evidence-adapter-design.md).

**Status:** Proposed draft. Not normative and not adopted.

**What these fixtures are not:**
- All Ed25519 keys in these vectors are public, **test-only** RFC 8032 §7.1 test-vector keys (never real, production, or personal keys).
- All endpoints (`http://127.0.0.1:8765/a2a/v1`) and descriptions are synthetic test fixtures; no hosted service or live endpoint is referenced.
- **Discovery metadata is never a trust root.** Every verification output must carry the exact fixed `CARD_SIGNATURE_NOTICE`:
  > A valid Agent Card signature proves only which key signed the card bytes; it does not prove that the advertised skills are trustworthy, and an Agent Card is never an artifact signature or publisher trust root.

## Cryptographic and schema profile

- **Signature object (`AgentCardSignature`):** Closed object with `protected` (canonical unpadded base64url JWS header), `signature` (canonical unpadded base64url 64-byte Ed25519 signature), and optional unprotected `header` (`{"kid": "<64-hex>"}`) treated strictly as an unauthenticated lookup hint cross-checked against `protected.kid`.
- **Protected header:** Closed object requiring `alg: "EdDSA"`, `typ: "JOSE"`, `kid` (64 lowercase hex SHA-256 of the raw 32-byte Ed25519 public key), and `jwk` (`{"kty": "OKP", "crv": "Ed25519", "x": "<43-char-b64url>"}`). Forbids `jku`, `x5u`, `crit`, algorithm downgrade, private JWK parameters (`d`), and any unexpected property.
- **Canonical payload:** Remove top-level `signatures`, drop null and empty strings, lists and objects, as A2A v1.0 AgentCard canonicalization does ([what this leaves unsigned](#content-the-signature-leaves-out)), and serialize with RFC 8785 (JCS) UTF-8 bytes (UTF-16 code-unit key ordering, ECMA-262 number formatting).
- **Strict Ed25519 verification:** Cofactorless RFC 8032 verification rejecting `S >= L`, non-canonical point encodings, small-order public keys `A`, and small-order `R` points.
- **Key continuity:** Refuses silent key swaps (unpinned signer keys) and unsigned cards once a card key is pinned. Supports dual-signed overlap rotation (`rotated-dual-signed`) and explicit rotation pins (`rotated-explicit-pin`).

## Content the signature leaves out

**Status:** Proposed draft. Not normative and not adopted.

Dropping empty values puts them outside the signature: anyone can add or remove one and the signature still matches. An empty field means the same as an absent one, so most of these changes do nothing. The others change what a client reads.

A verifier refuses a card with `invalid-card-payload` in either case:

1. **Dropping empty values would remove a list item, a map entry or anything inside a security requirement**, on the card or on a skill. A value also counts as empty when only empty values are left inside it. Security requirements are `securityRequirements` and the A2A 0.3 field `security`, which some parsers still read as `securityRequirements`. Examples are `{}` (anonymous access) or a scheme with an empty scope list in a requirement, `{}` in `skills`, and `"name": {}` in `securitySchemes`.
2. **A field name contains an underscore.** Protobuf JSON parsers read `security_schemes` as `securitySchemes`, so an unsigned `"security_schemes": {}` would erase the signed schemes. A2A JSON names never contain an underscore.

Names the card author chooses may contain underscores: security scheme names, OAuth scope names and everything inside an extension's `params`. An empty optional field, such as `"documentationUrl": ""`, `"examples": []` or `"securityRequirements": []`, is accepted.

A signer applies the same rule. It therefore cannot sign three things that A2A allows: a security requirement without scopes, a mutual TLS scheme without a description, and an OAuth scope without a description. Adding a scope or a description puts each one under the signature.

Signers should leave empty fields out altogether. The Go SDK 2.9.0 verifier does not drop empty values, so it refuses this profile's signature on any card that contains one, including `positive/card-scoped-requirement.json`.

**Limits.** The rule does not cover these cases:

- **Extension `params`.** Empty values inside `params` are unsigned and accepted, because only the extension defines what they mean. Treat an empty value there as absent.
- **Set but empty.** A parser can tell `"provider": {}` or `"iconUrl": ""` from an absent field. Treat both as absent.
- **A2A 0.3 cards.** If a card gives its login requirement only as `security`, or its endpoint only as `url`, an added empty `securityRequirements` or `supportedInterfaces` makes Python SDK 1.3.1 ignore the signed value. Use the A2A 1.0 names.
- **Parsers that ignore case.** Go SDK 2.9.0 reads an added `"securityrequirements": []` as `securityRequirements`, which erases the signed one. Its own signature verifier refuses that card. Do not combine this checker with a parser that ignores case.

## Test-only Ed25519 key anchors

| Label | Source (test-only, public RFC 8032 §7.1) | Public key SHA-256 (`kid`) |
| --- | --- | --- |
| Key A | RFC 8032 §7.1 Test Vector 1 | `21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9` |
| Key B | RFC 8032 §7.1 Test Vector 2 | `39f713d0a644253f04529421b9f51b9b08979d08295959c4f3990ee617f5139f` |
| Key C | RFC 8032 §7.1 Test Vector 3 | `dac073e0123bdea59dd9b3bda9cf6037f63aca82627d7abcd5c4ac29dd74003e` |

## Layout

| Path | Content |
| --- | --- |
| `positive/` | Valid signed Agent Cards that must pass schema, cryptographic, JCS, and key-continuity checks |
| `negative/` | Invalid or tampered signed Agent Cards, each violating one security or schema invariant |
| `check_a2a_card.py` | Standalone checker (stdlib RFC 8032 Ed25519 + RFC 8785 JCS + Draft 2020-12 JSON Schema) |

### Positive vectors (4)

| File | Description |
| --- | --- |
| `positive/card-pinned.json` | Single pinned key (Key A), `continuity: "pinned"` |
| `positive/card-rotated-dual-signed.json` | Dual-signed rotation overlap (incoming pinned Key B + outgoing Key A co-signature), `continuity: "rotated-dual-signed"` |
| `positive/card-jcs-unicode-edge.json` | Non-BMP UTF-16 key ordering edge case (`U+10000` before `U+E000`), ECMA-262 float normalization, and empty-string pruning |
| `positive/card-scoped-requirement.json` | Scoped security requirements on the card and a skill, underscores in names the author chooses, and an empty optional string and list |

### Negative vectors (22)

In each `unsigned-*` vector the signature still matches, because the change is outside it.

| File | Expected error | Schema rejects | Description |
| --- | --- | --- | --- |
| `negative/tampered-skill-description.json` | `invalid-signature` | — | Skill description modified after signing |
| `negative/modified-endpoint-url.json` | `invalid-signature` | — | Endpoint URL modified after signing |
| `negative/downgraded-alg-hs256.json` | `unsupported-alg` | `protectedHeader` | Algorithm downgraded to `HS256` |
| `negative/downgraded-alg-none.json` | `unsupported-alg` | `protectedHeader` | Algorithm downgraded to `none` |
| `negative/unknown-crit-header.json` | `unknown-critical-header` | `protectedHeader` | Unknown critical header (`crit: ["b64"]`) |
| `negative/external-jku-field.json` | `extra-protected-header-fields` | `protectedHeader` | External `jku` key URL in protected header |
| `negative/missing-signatures.json` | `missing-signature` | — | Missing top-level `signatures` field |
| `negative/empty-signatures.json` | `missing-signature` | — | Empty `signatures: []` array |
| `negative/kid-mismatch.json` | `kid-mismatch` | — | `protected.kid` does not match SHA-256 of `jwk.x` |
| `negative/silent-key-swap.json` | `silent-key-swap` | — | Valid signature by unpinned Key C while Key A is pinned |
| `negative/malleable-s-ge-l.json` | `invalid-signature` | — | Non-canonical malleable scalar `S' = S + L >= L` |
| `negative/small-order-pubkey.json` | `invalid-signature` | — | Small-order identity public key `A` satisfying `[S]B = R + [k]A` |
| `negative/small-order-r-point.json` | `invalid-signature` | — | Small-order identity `R` point satisfying `[S]B = R + [k]A` |
| `negative/extra-unexpected-property.json` | `extra-signature-fields` | `agentCardSignature` | Unexpected property on `AgentCardSignature` |
| `negative/unsigned-empty-requirement.json` | `invalid-card-payload` | — | `{}` (anonymous access) added to the card's `securityRequirements` |
| `negative/unsigned-empty-scope-list.json` | `invalid-card-payload` | — | Second scheme with an empty scope list added inside a security requirement |
| `negative/unsigned-empty-skill-requirement.json` | `invalid-card-payload` | — | `{}` (anonymous access) added to a skill's `securityRequirements` |
| `negative/unsigned-protobuf-field-name.json` | `invalid-card-payload` | — | `"security_schemes": {}` added to the card |
| `negative/unsigned-protobuf-skill-field-name.json` | `invalid-card-payload` | — | `"security_requirements": []` added to a skill |
| `negative/unsigned-legacy-security.json` | `invalid-card-payload` | — | A2A 0.3 `security` with an empty scope list added to a card signed without a requirement |
| `negative/unsigned-empty-skill.json` | `invalid-card-payload` | — | `{}` added to `skills` |
| `negative/unsigned-empty-scheme.json` | `invalid-card-payload` | — | `"added_scheme": {}` added to `securitySchemes` |

## Commands

From the repository root:

```sh
python3 -I test-vectors/a2a/check_a2a_card.py --verbose
python3 -m unittest tests/test_a2a_card_vectors.py -v
```
