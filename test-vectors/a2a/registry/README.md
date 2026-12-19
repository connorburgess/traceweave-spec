# A2A registry bundle test vectors (proposed)

Schema and cross-verification test vectors for the proposed `traceweave-a2a-registry-bundle-draft-1` manifest ([`schemas/a2a-registry-bundle.schema.json`](../../../schemas/a2a-registry-bundle.schema.json)), accompanying [`spec/a2a-consumer.md`](../../../spec/a2a-consumer.md) and the signed Agent Card vectors in [`test-vectors/a2a/README.md`](../README.md).

**Status:** Proposed draft. Not normative and not adopted.

**What these fixtures are not:**
- All Ed25519 key anchors in these manifests are derived from public, **test-only** RFC 8032 §7.1 test-vector keys (Key A and Key B from [`test-vectors/a2a/README.md`](../README.md)).
- No hosted service, public registry, or live endpoint is referenced or claimed.
- **Discovery metadata is never a trust root.** Every manifest must carry the exact fixed `CARD_SIGNATURE_NOTICE`:
  > A valid Agent Card signature proves only which key signed the card bytes; it does not prove that the advertised skills are trustworthy, and an Agent Card is never an artifact signature or publisher trust root.

## Layout

| Path | Content |
| --- | --- |
| `positive/` | Valid `traceweave-a2a-registry-bundle-draft-1` manifests passing Draft 2020-12 schema and key-continuity checks |
| `negative/` | Invalid manifests, each violating one schema or security invariant |

### Positive vectors (3)

| File | Continuity | Cross-checked card |
| --- | --- | --- |
| `positive/bundle-pinned.json` | `pinned` | [`../positive/card-pinned.json`](../positive/card-pinned.json) (Key A) |
| `positive/bundle-rotated-dual-signed.json` | `rotated-dual-signed` | [`../positive/card-rotated-dual-signed.json`](../positive/card-rotated-dual-signed.json) (Key B + Key A co-signature) |
| `positive/bundle-rotated-explicit-pin.json` | `rotated-explicit-pin` | [`positive/card-rotated-explicit-pin.json`](positive/card-rotated-explicit-pin.json) (Key B single-signed, explicit rotation from Key A; `cardRef: "card-rotated-explicit-pin.json"`) |

### Negative vectors (10)

| File | Violated invariant |
| --- | --- |
| `negative/neg-bad-digest.json` | Malformed non-64-hex `cardSha256` |
| `negative/neg-missing-notice.json` | Missing mandatory `notice` (`CARD_SIGNATURE_NOTICE`) |
| `negative/neg-wrong-notice.json` | Altered `notice` text |
| `negative/neg-invalid-continuity.json` | Unknown `continuity` value (`trust-on-first-use`) |
| `negative/neg-pinned-with-previous-key.json` | `previousSignerKeySha256` present when `continuity` is `pinned` |
| `negative/neg-rotated-missing-previous-key.json` | `previousSignerKeySha256` omitted when `continuity` is `rotated-dual-signed` |
| `negative/neg-extra-field.json` | Unexpected top-level field (`trusted`) |
| `negative/neg-raw-path.json` | Raw filesystem path in opaque `cardRef` |
| `negative/neg-raw-url.json` | Raw URL in opaque `cardRef` |
| `negative/neg-patch-wire-version.json` | Patch wire version (`1.0.1`) instead of Major.Minor (`1.0`) |

## Command

From the repository root:

```sh
python3 -m unittest tests/test_a2a_registry_bundle.py -v
```
