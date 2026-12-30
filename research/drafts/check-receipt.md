# Signed check receipt: format draft

Status: **proposed draft (`traceweave-check-receipt-draft-1`), 2026-12-30. Not normative and not adopted. Nothing writes or requires a receipt until the owner approves the format (§10).** It changes no existing format.

Files: [schema](../../schemas/check-receipt.schema.json), [vectors and checker](../../test-vectors/check-receipt/README.md), [example statement](../../test-vectors/check-receipt/statement-match.json).

## 1. Purpose and non-goals

A **check receipt** is a signed record that says: this commit was compared with that reference, under these settings, with this result. The reference is named only by a salted commitment, never by its contents.

It is for handing over code between teams, vendors or agents. A receiver can check offline who signed it and that it names the commit they received. A receiver who also gets the inputs can rerun the comparison.

**Non-goals:**
- It is not a verdict or a clearance, and has no pass or fail field.
- It is not a registration. It makes no claim about who made or held the code.
- It carries no matched places, file names or fingerprints. Those stay in the report.
- It defines no service, storage place or A2A operation.

## 2. What is reused and what is new

| Part | Source |
| --- | --- |
| Statement, DSSE envelope, bundle, Ed25519 rules | [Registration record](../../spec/registration-record.md) §3, §10.1: the bundle format is unchanged and only the predicate differs, as for a key event |
| Signer trust, key events, time evidence | Registration record §6, §8, §10, and the [trust policy](../../spec/trust-policy.md), unchanged |
| The commit's name | `traceweave-git-tree-manifest-v1`, [CI signing design](ci-signing-design.md) §1.2 |
| Catalogue commitments | `sha256-salted-catalogue-v1`, in the registration's `catalogue` shape (§4.4) |
| Settings and result | [Catalogue and report contract](../../spec/catalogue-report.md) §4, §5.8 |
| **New** | The predicate, and one salted commitment to the report body (§3.2) |

## 3. The statement

The subject is exactly one entry: the name `git-tree-manifest` and the SHA-256 of the checked commit's manifest. The manifest must say `paths all`, so the file counts always describe the whole commit.

The predicate type is `https://traceweave.org/predicate/check-receipt/draft-1`. Every object is closed: an unknown field is refused.

| Field | Content |
| --- | --- |
| `receiptVersion` | `traceweave-check-receipt-draft-1` |
| `candidate.commit` | The commit id, equal to the one in the manifest |
| `candidate.files` | Regular files in the commit (modes `100644` and `100755`) |
| `candidate.filesCovered` | Those whose SHA-256 is that of an `ok` entry in the candidate catalogue. The rest were not compared |
| `candidate.catalogue` | Salted commitment to the candidate catalogue |
| `reference` | Salted commitment to the reference catalogue |
| `settings` | The comparison configuration's values. `suppression` is `none` or a salted commitment to the suppression catalogue |
| `result.modes` | For each mode, how many candidate entries fall under `match`, `abstain`, `noMatch` and `notCompared` |
| `result.referenceComplete` | `true` exactly when every reference entry has status `ok` |
| `result.report` | Salted commitment to the report body |
| `implementation`, `specCommit` | As in a registration (§4.5): a clean, stamped build |
| `claims.checkedAt` | Optional. The signer's own statement of the time, never proof |
| `notice` | The fixed text of §6 |

### 3.1 Counting

Each candidate catalogue entry is counted once per mode, under its strongest outcome over all its pairs: `match`, then `abstain`, then `noMatch`. An entry with no compared pair in any mode is `notCompared`. The report counts pairs; the receipt counts candidate entries, because a pair count would reveal how many files the reference has.

A statement is refused as `receipt-inconsistent` unless all of these hold:
- the modes are those in `settings`;
- each mode's counts have the same non-zero total, and the same `notCompared`;
- `filesCovered` is at most `files`;
- the committed catalogues share one profile, and no two commitments are equal.

### 3.2 Why the report digest is salted

A report's plain `bodySha256` must not appear. The body is deterministic and contains the reference's digests. Anyone who holds the candidate and guesses the reference could rebuild the body and confirm the guess. The registration spec bans a plain catalogue digest for the same reason (§5). A plain configuration digest has the same fault when a suppression catalogue is used, so `settings` lists the values instead.

The new scheme `sha256-salted-report-v1` copies the catalogue scheme with its own prefix:

`SHA256("Traceweave-Report-v1" || 0x00 || R || L || B)`

`B` is the canonical report body, `L` its length as an unsigned 64-bit big-endian integer, and `R` a 32-byte random nonce.

### 3.3 Producer rules

A producer:
- reads the files from git's object store at the commit, not from the working tree;
- signs only a result it has just computed itself, and only when the report's status is `compared`;
- draws every new nonce from the operating system's random source, never uses one for two commitments, and never uses an all-zero one;
- makes a fresh report commitment for each receipt. This also keeps the signature's digest unguessable when it is sent to a time service;
- keeps the exact catalogue bytes, report body and nonces, privately;
- does not sign with an A2A Agent Card key, which has another purpose.

A reference commitment may be cited in many receipts. That is not nonce reuse: it is one commitment, made once.

## 4. What is signed

The signature covers the exact statement bytes under DSSE, as for a registration. Outside it, and so open to change without breaking the signature, are the time evidence, the listed public keys and any CI binding. Each of these is checked by its own rules.

A receipt can be signed in two ways:
- **With the signer's own key**, which the receiver lists in `trustedKeys`.
- **In CI**, with a throwaway key and a CI binding. The receipt has the one subject that the CI design's commit mode expects. A CI verifier must also accept the new predicate type. The CI design refuses tokens from pull request events, so a CI-signed receipt exists only after a push.

## 5. Verification

Every step works offline and reports its own outcome. There is no combined result.

1. **Bundle, signatures, key events, signer trust, time.** Registration record §10 steps 1–4, 9 and 10. Compare `checkedAt` as step 11 compares `createdAt`.
2. **Statement.** Refuse another predicate type (`predicate-type`), a wrong shape (`receipt-shape`) or counts that cannot be true (`receipt-inconsistent`).
3. **`commit`:** `match`, `mismatch` or `not-supplied`. Take the commit **you received**, build its manifest from your own clone, and compare its digest with the subject. Its commit id and file count must also agree. Do not look up the commit the receipt names and stop there.
4. **`candidateCatalogue`, `referenceCatalogue`, `suppressionCatalogue`:** `opens`, `does-not-open`, `not-supplied` or `not-used`. The supplied bytes and nonce must give the commitment, and the profile must agree. A nonce supplied for two commitments opens neither.
5. **`coverage`:** `agrees`, `disagrees` or `not-checked`. With the manifest and the candidate catalogue, recompute `filesCovered`. Every digest in the catalogue must belong to a regular file of the commit. This step needs nothing from the reference.
6. **`report`:** `agrees`, `disagrees`, `does-not-open` or `not-supplied`. The body must open its commitment, be a valid `compared` body, and give the receipt's settings and counts. Its input digests must be those of any opened catalogues.
7. **`rerun`:** `reproduced`, `different` or `not-run`. With all catalogues opened, run the comparison again. The counts and `referenceComplete` must agree, and so must the report body if supplied. A rerun from catalogues trusts that they describe the source files; a receiver holding the files should extract them again too.

What a receiver can check depends on what they hold:

| The receiver holds | They can check |
| --- | --- |
| The receipt only | Who signed it, under their own policy, and any time evidence |
| + the commit | That it names this commit |
| + the candidate catalogue and its nonce | Which files were covered |
| + the report and its nonce | That the signed counts are the report's |
| + the reference and its nonce, and any suppression catalogue and its nonce | The result itself, by rerunning it |

A receiver may refuse work that arrives without a receipt from a signer they trust. That is a rule about paperwork. The counts do not support an automatic pass or fail: no study has measured error rates for that use.

## 6. What a receipt does not say

Every receipt carries this fixed text, and any display of a receipt must show it:

> This receipt records that a comparison was run. It is not a clearance: a match is evidence for review, and finding none does not show that nothing was reused. Without the inputs, the result rests on the signer's word.

In particular, a receipt does not show:
- **that the code is clean.** `noMatch` means too little matching evidence under these settings. Uncovered files, `notCompared` entries and an incomplete reference were not fully compared;
- **that the result is true,** unless the receiver reruns it. A signer can sign false counts, and the vectors include one who does (`signer-hides-match`);
- **what the reference is,** or that it was the right one. A signer can commit to an empty or irrelevant reference;
- **that no other check was made.** A signer can run several and hand over the best one;
- **when the check ran.** `checkedAt` is a claim. Time evidence shows only that the signature existed no later than a given time;
- **authorship, originality, first creation, ownership or permission,** as in registration record §11.

A squash, rebase or merge makes a new commit, which needs a new receipt.

## 7. Privacy

Receipts are private by default. This is what one reveals to whoever reads it:

| Value | Reveals |
| --- | --- |
| Manifest digest, commit id | Which commit was checked, to anyone who has the repository or can look the id up |
| File counts | The commit's size and how much of it was covered |
| Salted commitments | Nothing about the contents until opened. **The same reference commitment in two receipts shows that the same reference was used** |
| Settings, profile | The language profile and matching settings, and whether a suppression catalogue was used |
| Result counts | How many candidate files matched. **This is a fact about the reference:** some of it resembles this code |
| `referenceComplete` | Whether part of the reference could not be compared |
| Public key | Links all receipts signed with it |
| CI binding, if any | Repository, workflow and triggering account ([CI signing design](ci-signing-design.md) §2.5) |

**Opening a commitment reveals everything it covers:**
- The candidate catalogue tells a receiver who has the code nothing new about the reference.
- The report reveals the digests and ids of the reference files and the matched places.
- The reference catalogue reveals the whole catalogue. Treat it like source code.

**Probing.** Someone who can get a receipt for any code they choose can learn what the reference contains, one question at a time. A producer must not issue receipts on request to people who may not know the reference. The [resolver threat model](resolver-threat-model.md) covers that risk.

**Evidence summaries are different.** A `traceweave-evidence-summary-draft-1` object holds plain catalogue and report digests. Do not send one with a receipt to someone who may not confirm the reference.

## 8. Relation to the report link and registrations

| | Report link (registration record §9) | Check receipt |
| --- | --- | --- |
| Says | This report's file is the registered file | This commit was compared, with this result |
| Signed | No | Yes |
| Names the commit | No | Yes |
| Shows the reference | The report's digests; the whole catalogue if opened | A commitment only |

They work together without a new field. If the reference was registered, the receipt copies the registration's `catalogue` object unchanged. A receiver who has both sees equal commitments, and so knows that the reference is the registered one, with whatever time evidence that registration has. A receiver who also gets the report can join it to the registration with a report link.

## 9. With A2A and CI

- **A2A.** A receipt travels as data beside the work. The Agent Card, the transport and a completed task add no trust to it; the receiver verifies it under their own policy. The draft adds no operation to the adapter. The [consumer guide](../../spec/a2a-consumer.md) changes only if the format is adopted.
- **CI.** A run that signs a receipt stores it as a run artifact, the default already chosen for CI records. Receipts are not committed to the repository or put in commit trailers.

## 10. Decisions for the owner

1. **What does a receipt name?** Recommended: one whole commit, through the existing git tree manifest, with the commit id readable. Uncommitted work then cannot have a receipt, and a squash or rebase needs a new one. The alternative is a list of files, which also covers work outside git but can leave files out silently.
2. **May receipts show that they used the same reference?** Recommended: yes, by citing one commitment for each version of the reference. A receiver can then require "checked against that reference". The cost is that receipts can be linked to each other. A signer who minds can make a fresh commitment.
3. **How much of the result can everyone read?** Recommended: the counts per mode, plus the covered files. The alternatives are a single "needs review" flag, which is easily read as pass or fail, or the full report, which exposes the reference.
4. **Who may sign?** Recommended: both a signer's own key and CI, with the receiver's policy deciding. CI-signed receipts then exist only after a push, because the approved CI design refuses pull request runs. The alternative is CI only, which excludes agents and vendors who do not use GitHub.
5. **Is the fixed notice in §6 right, and should there be no pass or fail field?** Recommended: yes to both. The text is signed into every receipt, so changing it later means a new version.

## 11. Before adoption

The owner's decisions above, a review by someone other than the author, and wording for how tools display a receipt (the registration §11 list has no receipt lines). A second implementation should pass the vectors before the format is called stable.
