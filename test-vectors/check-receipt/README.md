# Check receipt vectors (`traceweave-check-receipt-draft-1`, proposed)

Vectors for the [check receipt draft](../../research/drafts/check-receipt.md). **Status: proposed. Not normative and not adopted.**

Everything here is synthetic. The signing key and the nonces are derived from public labels; never use them. The catalogues and reports are read by reference from the [matching vectors](../matching/README.md).

| Path | Content |
| --- | --- |
| `statement-match.json` | The signed statement of `bundles/match.json`, laid out for reading |
| `bundles/` | Signed receipts, in the unchanged registration bundle format |
| `manifests/` | Git tree manifests of synthetic commits (`traceweave-git-tree-manifest-v1`; the records end in NUL bytes) |
| `cases/positive/` | 5 cases: all inputs, no inputs, the candidate side only, no match with suppression, and a partial check |
| `cases/negative/` | 17 cases: 12 refused receipts, and 5 receipts whose signature is valid but whose inputs or result do not agree |
| `check_receipts.py` | The checker, with self-tests |
| `build_fixtures.py` | Rebuilds every file; `--check` compares only |

```sh
python3 -I test-vectors/check-receipt/check_receipts.py --verbose
python3 -I test-vectors/check-receipt/build_fixtures.py --check
```

**Not covered:**
- Signer trust, key events, time evidence and the CI binding follow their own specifications unchanged and have their own vectors. The bundles here carry no time evidence and no CI binding.
- The rerun starts from the catalogues. It does not extract the source files again.
- The manifests are not rebuilt from a clone; the [CI signing vectors](../ci-signing/README.md) cover that.
- A `nonceHex` used for two commitments has no vector.
