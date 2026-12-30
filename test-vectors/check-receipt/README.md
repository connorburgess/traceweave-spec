# Check receipt vectors (`traceweave-check-receipt-draft-1`, proposed)

Vectors for the [check receipt draft](../../research/drafts/check-receipt.md). **Status: proposed. Not normative and not adopted.**

Everything here is synthetic. The signing key and the nonces are derived from public labels; never use them. The catalogues and files come from the [matching vectors](../matching/README.md) and extraction vectors.

| Path | Content |
| --- | --- |
| `statement-match.json` | The signed statement of `bundles/match.json`, laid out for reading |
| `bundles/` | Signed receipts, in the unchanged registration bundle format |
| `manifests/` | Git tree manifests of synthetic commits (`traceweave-git-tree-manifest-v1`; the records end in NUL bytes) |
| `inputs/` | Report bodies, and catalogues that differ from the matching vectors' |
| `cases/positive/` | 12 cases in which no step disagrees |
| `cases/negative/` | 59 cases: 20 refused receipts, and 39 whose signature is valid and in which at least one step fails |
| `check_receipts.py` | The checker, with self-tests |
| `build_fixtures.py` | Rebuilds every file; `--check` compares only |

**A positive case is not a good receipt.** In three of them every step agrees and the result still misleads; a signed field shows why. `suppression-is-reference` and `suppression-near-reference` hide a true match behind the common-code list, which `noMatchSuppressed` shows. `minimum-out-of-reach` uses a minimum that nothing can meet, which `settings` shows.

```sh
python3 -I test-vectors/check-receipt/check_receipts.py --verbose
python3 -I test-vectors/check-receipt/build_fixtures.py --check
python3 -m unittest tests.test_check_receipt
```

The unit test also switches off each of the checker's own checks in turn, and requires the vectors to notice.

**Not covered:**
- Signer trust, key events and time evidence follow the registration record unchanged and have their own vectors. The bundles here carry no time evidence. The separate policy for receipts (draft §4.1) is a rule about which policy to supply, so it has no vector.
- The checker has no lexer. In the extraction steps, an extraction vector's recorded tokens stand in for reading the source file, and the fingerprints are computed again from them.
- The manifests are not rebuilt from a clone; the [CI signing vectors](../ci-signing/README.md) cover that.
- The batch-joining rule (draft §3.4) has no vector of its own. A joined body is checked like any other.
