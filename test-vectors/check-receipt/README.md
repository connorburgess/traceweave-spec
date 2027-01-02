# Check receipt vectors (`traceweave-check-receipt-draft-1`)

Vectors for the [check receipt draft](../../research/drafts/check-receipt.md). **Status:** format approved by the owner on 2027-01-02; implementations may adopt it (RCPT.3, RCPT.4 open). Not part of the normative documents in `spec/`.

Everything here is synthetic. The signing key and the nonces are derived from public labels; never use them. The catalogues and files come from the [matching vectors](../matching/README.md) and extraction vectors.

| Path | Content |
| --- | --- |
| `statement-match.json` | The signed statement of `bundles/match.json`, laid out for reading |
| `bundles/` | Signed receipts, in the unchanged registration bundle format |
| `manifests/` | Git tree manifests of synthetic commits (`traceweave-git-tree-manifest-v1`; the records end in NUL bytes) |
| `inputs/` | Report bodies, catalogues that differ from the matching vectors', trust policies, and malformed files of a receiver |
| `cases/positive/` | 31 cases in which no step fails |
| `cases/negative/` | 176 cases: 123 in which the verification is refused with one code, and 53 whose signature is valid and in which at least one step fails |
| `check_receipts.py` | The checker, with self-tests |
| `build_fixtures.py` | Rebuilds every file; `--check` compares only |

**A positive case is not a good receipt.** In some of them no step fails and the result still misleads. In these, a signed field shows why, and `settings` is `differs` when the receiver's expected settings are supplied:
- `suppression-is-reference` and `suppression-near-reference` hide a true match behind the common-code list. `noMatchSuppressed` shows it too.
- `minimum-out-of-reach`, `merge-gap-too-small` and `extraction-too-coarse` hide a true match behind the matching settings. In the last two the files are identical.

In two others the signer states settings that were not used, and `settings` is `as-expected`: `stated-extraction-false-receipt-and-commit` and `stated-merge-gap-false-candidate-side`. Only further inputs show it, as the negative cases `stated-extraction-false` and `stated-merge-gap-false` do. There the catalogues and the report state the true settings. A signer can make those state the false ones too:
- `repeated-merge-gap-false`: the report repeats the false merge gap and agrees. Only the rerun shows it.
- `repeated-extraction-false`: the catalogues repeat the false extraction values, and the rerun gives the signed result. Only extracting the files again shows it.

Each has a positive twin without the input that shows it.

**Left-out fields.** The builder reads the required fields from the schema and writes one `left-out-…` case for each place a field has in a receipt: 51 fields in 68 places, because a commitment appears three times and the counts once per mode. The checker reads the schema too, and fails if any place has no refused vector.

**Inputs of a case.** `receiptPolicy` and `expectedSettings` are the receiver's own files (draft §4.1, §5). `registrationPolicy` is there only to show that it is never used. Source files have no names, because they are matched to catalogue entries by digest. An input given as `spaces` is that many space characters, to stand for a file that is too large to read.

```sh
python3 -I test-vectors/check-receipt/check_receipts.py --verbose
python3 -I test-vectors/check-receipt/build_fixtures.py --check
python3 -m unittest tests.test_check_receipt
```

The unit test also switches off each of the checker's own checks in turn, and requires the vectors to notice.

**Not covered:**
- Key events and time evidence follow the registration record unchanged and have their own vectors. The checker reads time evidence only when no receipt policy is given, when it can be refused but is not evaluated, and it reads no key events. So `disputed`, the time bounds and the outcome for `checkedAt` have no vector here.
- Most faults of a policy or an envelope are left to the registration vectors. Here are only those that pin the order of draft §5.1.
- The checker has no lexer. In the extraction steps, an extraction vector's recorded tokens stand in for reading the source file, and the fingerprints are computed again from them.
- The manifests are not rebuilt from a clone; the [CI signing vectors](../ci-signing/README.md) cover that.
- The batch-joining rule (draft §3.4) has no vector of its own. A joined body is checked like any other.
