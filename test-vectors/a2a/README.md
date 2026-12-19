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
- **Canonical payload:** Remove top-level `signatures`, prune empty strings/lists/objects matching A2A v1.0 AgentCard canonicalization, and serialize with RFC 8785 (JCS) UTF-8 bytes (UTF-16 code-unit key ordering, ECMA-262 number formatting).
- **Strict Ed25519 verification:** Cofactorless RFC 8032 verification rejecting `S >= L`, non-canonical point encodings, small-order public keys `A`, and small-order `R` points.
- **Key continuity:** Refuses silent key swaps (unpinned signer keys) and unsigned cards once a card key is pinned. Supports dual-signed overlap rotation (`rotated-dual-signed`) and explicit rotation pins (`rotated-explicit-pin`).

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

### Positive vectors (3)

| File | Description |
| --- | --- |
| `positive/card-pinned.json` | Single pinned key (Key A), `continuity: "pinned"` |
| `positive/card-rotated-dual-signed.json` | Dual-signed rotation overlap (incoming pinned Key B + outgoing Key A co-signature), `continuity: "rotated-dual-signed"` |
| `positive/card-jcs-unicode-edge.json` | Non-BMP UTF-16 key ordering edge case (`U+10000` before `U+E000`), ECMA-262 float normalization, and empty-string pruning |

### Negative vectors (14)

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

## Commands

From the repository root:

```sh
python3 -I test-vectors/a2a/check_a2a_card.py --verbose
python3 -m unittest tests/test_a2a_card_vectors.py -v
```
