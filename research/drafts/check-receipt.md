# Signed check receipt: format draft

Status: **approved by the owner on 2027-01-02 (§10); implementations may adopt it (RCPT.3, RCPT.4 open).** Format `traceweave-check-receipt-draft-1`, written 2026-12-30 and revised after non-author reviews. On 2027-01-02 a follow-up settled points where two tools could have disagreed (mainly §3.3, §4, §5 and §5.1); it changed no signed field, limit or owner decision. It is not part of the normative documents in `spec/`, and it changes no existing format.

Files: [schema](../../schemas/check-receipt.schema.json), [vectors and checker](../../test-vectors/check-receipt/README.md), [example statement](../../test-vectors/check-receipt/statement-match.json).

## 1. Purpose and non-goals

A **check receipt** is a signed record in which the signer says: I compared this commit with this reference, under these settings, with this result. The reference is named only by a salted commitment, never by its contents.

It is for handing over code between teams, vendors or agents. A receiver can check offline who signed it and that it names the commit they received. A receiver who also gets the inputs can check more, up to repeating the whole comparison (§5).

**Non-goals:**
- It is not a verdict or a clearance, and has no pass or fail field.
- It is not a registration. It makes no claim about who made or held the code.
- It carries no matched places, file names or fingerprints. Those stay in the report.
- It defines no service, storage place or A2A operation.
- **This version has no receipts signed by a CI identity** (§9).

## 2. What is reused and what is new

| Part | Source |
| --- | --- |
| Statement, DSSE envelope, bundle, Ed25519 rules | [Registration record](../../spec/registration-record.md) §3, §10.1: the bundle format is unchanged and only the predicate differs, as for a key event |
| Signer trust, key events, time evidence | Registration record §6, §8, §10, and the [trust policy](../../spec/trust-policy.md), unchanged; which keys count is §4.1 |
| The commit's name | `traceweave-git-tree-manifest-v1`, [CI signing design](ci-signing-design.md) §1.2 |
| Catalogue commitments | `sha256-salted-catalogue-v1`, in the registration's `catalogue` shape (§4.4) |
| Settings and result | [Catalogue and report contract](../../spec/catalogue-report.md) §4, §5.8 |
| **New** | The predicate, and one salted commitment to the report body (§3.2) |

## 3. The statement

The subject is exactly one entry: the name `git-tree-manifest` and the SHA-256 of the checked commit's manifest. The manifest must say `paths all`, so nothing in the commit is left out of the counts.

The predicate type is `https://traceweave.org/predicate/check-receipt/draft-1`. Every object is closed: an unknown field is refused. Every field in the table is required except `claims.checkedAt`. A number is a plain JSON integer, never written `-0`, with a fraction or with an exponent, as in a registration.

| Field | Content |
| --- | --- |
| `receiptVersion` | `traceweave-check-receipt-draft-1` |
| `candidate.commit` | The commit id, equal to the one in the manifest |
| `candidate.files` | Regular files in the commit (modes `100644` and `100755`) |
| `candidate.filesCovered` | Those whose SHA-256 is that of an `ok` entry in the candidate catalogue. The rest were not compared |
| `candidate.otherEntries` | Symbolic links and submodules in the commit. None is compared, and a submodule's own files are not counted anywhere |
| `candidate.catalogue` | Salted commitment to the candidate catalogue |
| `reference` | Salted commitment to the reference catalogue |
| `settings` | Every value that decides what counts as a match, readable without any input (§3.5). `suppression` is `none` or a salted commitment to the suppression catalogue, the list of code treated as common |
| `result.modes` | For each mode, how many candidate entries fall under each outcome of §3.1 |
| `result.referenceComplete` | `true` exactly when every entry **in the reference catalogue** has status `ok`. Files the signer left out of the catalogue are invisible here |
| `result.report` | Salted commitment to the report body |
| `implementation`, `specCommit` | As in a registration (§4.5): a clean, stamped build |
| `claims.checkedAt` | Optional. The signer's own statement of the time, never proof |
| `notice` | The fixed text of §6 |

A Git LFS file is stored in git as a small pointer. The receipt sees only the pointer and counts it as a regular file, not covered unless a catalogue names it.

### 3.1 Counting

Each candidate catalogue entry is counted once per mode, under its strongest outcome over all its pairs, in this order:

1. `match`
2. `abstain`: a **mode** of a compared pair has an outcome of class `abstain` (catalogue and report contract §6.4). The contract gives the same class to a whole **pair** with too few tokens, but that pair was not compared, so it counts under 5 (vector `too-short`)
3. `noMatchSuppressed`: no match, but the entry shares at least one fingerprint with the reference that the suppression catalogue lists as common
4. `noMatch`: any other no-match
5. `notCompared`: no pair was compared

**Why `noMatchSuppressed` exists.** A signer who lists the reference itself as common code turns a true match into no match. Counting only the report's `common-only` code would not show this reliably: with most of the reference listed, the same match becomes `below-minimum-evidence` (vectors `suppression-is-reference`, `suppression-near-reference`). The count is a reason to ask what was suppressed. It is not evidence of bad faith, because ordinary common code produces it too.

The report counts pairs. The receipt counts candidate entries, because a pair count would reveal how many files the reference has.

A statement is refused as `receipt-inconsistent` unless all of these hold:
- the modes are those in `settings`;
- each mode's counts have the same non-zero total, and the same `notCompared`;
- the total is at most `files`, and `filesCovered` is at most `files`;
- the entries that were compared are at most `filesCovered`;
- `noMatchSuppressed` is 0 when `suppression` is `none`;
- the committed catalogues share one profile, and no two commitments are equal;
- the readable extraction values give the profile's `configSha256` (§3.5).

### 3.2 Why the report digest is salted

A report's plain `bodySha256` must not appear. The body is deterministic and contains the reference's digests. Anyone who holds the candidate and guesses the reference could rebuild the body and confirm the guess. The registration spec bans a plain catalogue digest for the same reason (§5). A plain configuration digest has the same fault when a suppression catalogue is used, so `settings` lists the values instead. The extraction configuration names no private file, so its digest may appear.

The new scheme `sha256-salted-report-v1` copies the catalogue scheme with its own prefix:

`SHA256("Traceweave-Report-v1" || 0x00 || R || L || B)`

`B` is the canonical report body, `L` its length as an unsigned 64-bit big-endian integer, and `R` a 32-byte random nonce.

### 3.3 Producer rules

A producer:
- reads the files from git's object store at the commit, not from the working tree;
- signs only a result it has just computed itself, and only when the report's status is `compared`;
- draws every new nonce from the operating system's random source, never uses one for two commitments, and never uses an all-zero one;
- puts in the candidate catalogue every regular file of the commit that it takes to be in the receipt's language, and no file from elsewhere. Files with equal bytes share one entry (contract §3.2) and each counts in `filesCovered` (vector `same-bytes-twice`). A file over the size limit has no digest, so each gets its own entry. How a tool recognises a language is not fixed here, so two tools may cover different files; `files` and `filesCovered` show how many were left;
- writes `checkedAt` only when the signer states a time. A tool never fills it in, from its own clock or otherwise, as for a registration's `createdAt` (registration record §4.6);
- writes the statement as canonical JSON (RFC 8785);
- makes a fresh report commitment for each receipt. This also keeps the signature's digest unguessable when it is sent to a time service;
- keeps the exact catalogue bytes, report body and nonces, privately;
- does not sign with an A2A Agent Card key, which has another purpose.

A reference commitment may be cited in many receipts. That is not nonce reuse: it is one commitment, made once. The same holds for a commitment to a common-code list, so a receiver can expect a particular one.

### 3.4 Several languages, and work done in batches

**One receipt covers one language profile.** It holds one candidate catalogue, one reference catalogue and one report, and the engine compares files only within a profile. A commit with Go and Python files needs two receipts, which name the same commit. Each says nothing about the other's files: they are part of `files` and not of `filesCovered`. Nothing in one receipt says that others exist, so a receiver who expects several languages must ask for each.

**Batches are joined before signing.** A pair's result does not depend on the other files in its catalogue, so a producer may compare in batches if:
1. every batch uses the same configuration and the same suppression catalogue;
2. the batches together contain every pair of the whole candidate and reference catalogues, each once;
3. the pairs are put in the contract's order, under the input digests and file counts of the whole catalogues.

The joined body must be byte-identical to that of a single run, and the receipt signs that one body. Receipts for single batches are not allowed, because each would look like a check of the whole reference. A pair may not be skipped because it cannot match: its entry in the body has counts that the report needs.

**A joined report is large, so its size is limited.** It lists every pair of files, including pairs that share nothing. In the vectors such a pair takes at least 1,058 bytes:

| Files | Smallest report |
| --- | --- |
| 100 × 100 | about 11 MB |
| 250 × 250 | about 66 MB |
| 500 × 500 | about 265 MB |
| 5,000 × 5,000 | about 26 GB |

A report body signed by a receipt is at most **64 MiB** (67,108,864 bytes). That is about 63,000 pairs that share nothing, or roughly 250 files on each side for one language. Pairs that do share code take more. A producer must refuse to make a receipt above the limit, and must not shorten the catalogues to fit. A verifier does not read a larger report and treats it as not supplied.

**Each catalogue is limited too, and that limit is reached much sooner.** Every catalogue a receipt commits to (candidate, reference and suppression) is at most **1 MiB** (1,048,576 bytes), the limit the repository's checkers already use ([core](../../spec/core.md#private-catalogue-commitment)). In the vectors a catalogue is about 14 to 16 times the size of its source, so 1 MiB holds very roughly 70 KB of code per side. That is a rough estimate from small files. The same two rules apply: a producer must refuse, and a verifier treats a larger catalogue as `not-supplied`, so coverage, extraction and the rerun cannot be checked. This draft keeps the existing limit because other formats share it; raising it is a separate change.

A report that counts empty pairs instead of listing them would suit large projects. But it changes the report contract, its canonical bytes and both engines, and a reader could no longer see which pairs were empty. This version therefore sets the limit. A shorter report is left to a later version, if large projects need receipts.

The project check proposed for the implementation repository does not yet meet these rules. It reads files from disk, skips pairs that cannot match, and makes no joined body. It would need a mode that reads a commit and completes the body.

### 3.5 Which settings are readable

**Every setting that can change an outcome is a plain value, except the contents of the common-code list,** which stay behind a commitment. Two identical files can come out as `noMatch` if a setting is chosen badly (vectors `merge-gap-too-small`, `extraction-too-coarse`), so a digest is not enough.

| Setting | What a bad choice does |
| --- | --- |
| `extraction.k` | A long token run misses short or edited copies |
| `extraction.window` | A wide window keeps too few fingerprints to reach the minimum |
| `extraction.maxInputBytes` | A low limit leaves larger files `notCompared` |
| `minRegionDistinctHashes` | A high minimum turns matches into no match |
| `mergeGap` | A small gap splits one match into pieces below the minimum |
| `maxSeedsPerMode` | A low limit turns matches into `abstain` |
| `suppression` | Listing the reference as common code hides matches (§3.1) |
| `modes` | Must be all of the profile's modes |
| `maxRegionsPerMode` | Changes only how many places the report lists. Included so that the configuration can be rebuilt |

The language rules, normalization and hash are fixed by the profile's `id` and `version`, which are readable too.

**These are the settings the signer states.** A verifier rebuilds the extraction configuration from the profile, `modes` and `extraction`, and its SHA-256 must be `profile.configSha256`. This needs no inputs, but it shows only that the stated values and the stated digest agree with each other. A signer can state the usual values and digest over catalogues made with others (vector `stated-extraction-false`). In that vector the catalogue gives the lie away, because its profile must be the receipt's; in `stated-merge-gap-false` the report does. But the signer makes the catalogues and the report too, so these can state the same false settings:
- Opening a catalogue shows that it **declares** the same extraction values. Only extracting the files again (§5 step 6) shows whether its fingerprints were made with them.
- The report shows that it **declares** the same comparison settings. If it states a false `mergeGap`, only the rerun (§5 step 10) can show that the stated settings do not give this result.

A receiver without those inputs relies on the signer for the settings, as for the result.

A receipt for a profile the verifier does not know is refused as `unsupported-profile`.

## 4. What is signed

The signature covers the exact statement bytes under DSSE, as for a registration. The time evidence and the listed public keys are outside it, and each is checked by its own rules. A verifier accepts any strict JSON, canonical or not, because the signature covers the exact bytes (vector `statement-not-canonical`).

**A receipt has exactly one signature.** The bundle format allows up to 64, but a receipt is one signer's statement, and a list of signatures is not itself signed, so anyone could add theirs. Any other number is refused as `receipt-signatures` (vectors `co-signed`, `no-signature`), as a key event is (registration record §8). A second party who ran the check signs a receipt of their own.

### 4.1 Whose signature counts

**Trusting a key for registrations does not trust it for receipts.** A registration says "I held these bytes". A receipt asks the receiver to believe a result. The existing policy lists `trustedKeys` without a purpose, so a receiver keeps **a separate policy file for receipts**, in the same format, that lists only the keys they trust to report a check. A verifier must be given that policy by name and must not fall back to the one for registrations. No format changes.

- **The input.** A tool takes the receipt policy as an input of its own, named for receipts. The format has no field for its purpose, so a tool cannot notice that it was handed the wrong file.
- **No receipt policy given:** the receipt is not refused. `signerTrust` is `not-evaluated`, never `trusted` or `untrusted`, even if a registration policy is at hand that lists the key (vector `no-receipt-policy`). Time evidence is not evaluated either, because its roots come from the policy, and `checkedAt` is `not-compared`, or `absent` when it is not stated. The other steps run as usual. A display must say that the signer was not checked. **Malformed time evidence or key events still refuse the receipt** (§5.1 row 11): every check of registration record §10 that needs no policy is made, including the form of each token or proof, and only those that need the policy's roots, files, keys or dates are left out (vectors `time-evidence-without-policy`, `time-evidence-malformed`, `time-evidence-wrong-target`).
- **A receipt policy that does not list the key:** `untrusted`, although the signature is valid (vectors `signer-untrusted`, `signer-trusted-for-registrations-only`).
- **A malformed receipt policy** refuses the verification, with the codes of registration record §10 (§5.1).

## 5. Verification

Every step works offline and reports its own outcome. A failure in one step does not change another step's outcome. There is no combined result. The codes that refuse a receipt altogether, and their order, are in §5.1.

1. **Bundle, signatures, key events, signer trust, time.** Registration record §10 steps 1–4, 9 and 10, under the receipt policy (§4.1). `signatures` and `signerTrust` are lists with one entry each, for the one signature. The entry of `signatures` is `valid` or `unknown-key`, and that of `signerTrust` is `trusted`, `untrusted`, `disputed` or `not-evaluated`. A signature whose key is not in the bundle is `unknown-key`, and its signer `not-evaluated` (vector `key-not-in-bundle`). Compare `checkedAt` as step 11 compares `createdAt`.
2. **Statement.** Refuse a payload that is not strict JSON, another predicate type, a wrong shape, a profile you do not know, or counts or settings that cannot be true (§5.1).
3. **`settings`:** `as-expected`, `differs` or `not-checked`. Compare the profile's `id` and `version` and every value in `settings` with the ones **you** chose beforehand. Take them from your own file of expected settings (below), never from the receipt or its signer. Without that file the outcome is `not-checked`. The suppression value you expect is `none` or a commitment you have agreed to. This step needs only the receipt, so it compares the settings the signer **states**. A catalogue and a report only declare settings too. Only extracting the files again (step 6) can show false extraction values that the catalogue repeats, and only the rerun (step 10) a false `mergeGap` or other comparison setting that the report repeats (§3.5). `differs` is not a failure: it says that the result answers another question than yours, and a display must list each difference (§6).
4. **`commit`:** `match`, `mismatch` or `not-supplied`. Take the commit **you received**, build its manifest from your own clone, and compare its digest with the subject. Its commit id, file count and count of other entries must also agree. Do not look up the commit the receipt names and stop there.
5. **`candidateCatalogue`, `referenceCatalogue`, `suppressionCatalogue`:** `opens`, `does-not-open`, `not-supplied` or `not-used`. The supplied bytes and nonce must give the commitment, the catalogue must be valid, and its profile must be the receipt's. A catalogue that gives the commitment but is not valid is `does-not-open`. A nonce supplied twice opens neither commitment. **Every nonce you supply counts here,** also that of an input that is too large to read or that the receipt does not use (vectors `oversized-input-repeats-nonce`, `unused-input-repeats-nonce`).
6. **`candidateExtraction`, `referenceExtraction`, `suppressionExtraction`:** `agrees`, `disagrees`, `incomplete`, `not-run` or `not-used`. Extract that side's source files again with the receipt's extraction values, and compare the result with the opened catalogue, entry by entry, as described below. **Without this step a catalogue's fingerprints are only the signer's word:** false ones can sit beside a file's true digest (vector `candidate-fingerprints-forged`). For the candidate it needs the commit and nothing of the reference.
7. **`coverage`:** `agrees`, `disagrees` or `not-checked`. When `commit` is `match` and the candidate catalogue opens, recompute `filesCovered` from the manifest; otherwise `not-checked`. Every digest in the catalogue must belong to a regular file of the commit. An entry for a file over the size limit has no digest, so those are counted: the manifest must list at least as many regular files longer than `maxInputBytes` as the catalogue has entries without a digest. If not, the outcome is `disagrees` (vectors `file-entered-as-too-large-without-source-files`, `file-over-limit-without-entry`).
8. **`report`:** `agrees`, `disagrees`, `does-not-open` or `not-supplied`. The body must open its commitment, be a valid `compared` body, and give the receipt's settings and counts. `referenceComplete` must not contradict its pairs (below). Its input digests must be those of any opened catalogues. A body that opens the commitment but is not a valid `compared` body is `disagrees` (vector `report-not-json`).
9. **`reportFiles`:** `in-commit`, `not-in-commit` or `not-checked`. When `commit` is `match` and the report opens as a valid `compared` body, every candidate digest in the report must belong to a regular file of the commit. An entry without a digest is skipped. Otherwise `not-checked`.
10. **`rerunFromCatalogues`:** `same-result`, `different` or `not-run`. With all catalogues opened, run the comparison again. The counts and `referenceComplete` must agree with the receipt. The new body must also equal the supplied report, **but only if that report opened in step 8 and is a valid `compared` body.** One that did not, or that was too large to read, is ignored here, because step 8 already reports it (vectors `report-wrong-nonce`, `report-not-json-all-inputs`). **This repeats the comparison, not the extraction.** It says nothing about whether the catalogues describe the files.

**The expected settings (step 3)** are a local file of the receiver's own. They cannot be kept in the trust policy, which is a closed format and refuses other fields (vector `policy-with-settings`). The file is one JSON object with exactly two fields, `{"profile": {"id": …, "version": …}, "settings": {…}}`:
- `settings` has the same shape as `settings` in a receipt, with every field present. The schema has it as `$defs/expectedSettings`.
- The outcome is `as-expected` when the profile's `id` and `version` and the whole `settings` object equal the receipt's as JSON values, with lists in the same order. Otherwise it is `differs`.
- A file that is over 1 MiB, is not strict JSON, repeats a key, lacks or adds a field, or otherwise does not match `$defs/expectedSettings`, for example with a `mergeGap` of 0 or `"4"`, refuses the verification as `expected-settings-shape`. It is never read as `differs` or `not-checked` (vectors `expected-settings-incomplete`, `expected-settings-repeated-key`, `expected-settings-zero`, `expected-settings-text-for-number`).

**Matching source files to entries (step 6).** An entry's `id` is a free label. It is not a path, and it is never compared with a file name.
1. An entry with a digest belongs to the supplied file whose bytes have that SHA-256. Extract that file. Everything in the entry except `id` must equal the result; if not, the outcome is `disagrees`.
2. An entry without a digest is for a file over `maxInputBytes`, and cannot be told from another such entry. There must be at least as many supplied files over that limit as there are such entries.
3. A file is **left over** if it is within the limit and its digest is in no entry, or if there are more files over the limit than entries without a digest.
   - **Candidate:** left-over files are the ones that were not covered, and `files` and `filesCovered` show how many. They are ignored if every entry has a file (vectors `source-file-without-entry`, `file-over-limit-without-entry`).
   - **Reference and suppression:** a left-over file is `disagrees`, because nothing in the receipt shows that it was left out (`reference-file-without-entry`). So supply only the files you were given as that catalogue's source.
4. If some entry has no file under rule 1 or 2, the outcome is `disagrees` when a file is left over, because that file may be hidden behind the entry (`file-entered-as-too-large`, `reference-file-entered-as-too-large`). When none is, it is `incomplete` (`source-files-partial`, `source-file-over-limit-missing`). A false entry outweighs a missing file (`source-files-partial-forged`). `incomplete` does not say that the entries without a file are true, and a display must say how many there are.
5. With no source files at all, or when the catalogue did not open, the outcome is `not-run`.

For the candidate, the source files are the regular files of the commit you received.

**What the pairs show about `referenceComplete` (step 8).** Take the first rule that applies:
1. Every reference entry named in the pairs is in at least one `compared` pair: it must be `true`.
2. Some pair has the code `reference-extraction-error`: it must be `false`.
3. Some pair has the code `insufficient-tokens`, and its candidate entry is in another pair that was `compared`. The reference entry was then the short one: it must be `false`.
4. Otherwise the pairs do not show it, and either value passes this step.

What a receiver can check depends on what they hold:

| The receiver holds | They can check |
| --- | --- |
| The receipt only | Who signed it, under their own policy, any time evidence, and whether the settings the signer states are the ones they expect |
| + the commit | That it names this commit |
| + the candidate catalogue and its nonce | Which files were covered. Opening it shows that it declares the stated extraction values; extracting the files again shows whether its fingerprints were made with them |
| + the report and its nonce | That the signed counts and settings are the ones the report states, and that it is about this commit's files. Not that the comparison was run with those settings |
| + the reference catalogue, any suppression catalogue, and their nonces | That comparing these catalogues under the stated settings gives the signed result |
| + the source files of the reference and of any suppression catalogue | Extraction and comparison, both repeated in full. Still not whether files were left out of the reference |

A receiver may refuse work that arrives without a receipt from a signer they trust. That is a rule about paperwork. The counts do not support an automatic pass or fail: no study has measured error rates for that use.

### 5.1 When a receipt is refused

A refused receipt has no other outcome, and exactly one code is reported: **the first in this order.**

| | Checked | Code |
| --- | --- | --- |
| 1 | The receipt policy, if given: over 1 MiB; a repeated key; keys named by hint; anything else malformed | `input-too-large`; `duplicate-key`; `key-identity-by-hint`; `result-mismatch` |
| 2 | The expected settings, if given | `expected-settings-shape` |
| 3 | The bundle file: over 16 MiB; a repeated key; otherwise not strict JSON | `input-too-large`; `duplicate-key`; `envelope-shape` |
| 4 | The envelope's `signatures` is a list of any length but one | `receipt-signatures` |
| 5 | The rest of the bundle, the envelope and the listed keys | `envelope-shape` |
| 6 | The payload: a repeated key; otherwise not strict JSON | `duplicate-key`; `statement-shape` |
| 7 | The payload is an object whose `predicateType` is missing or another one | `predicate-type` |
| 8 | Anything else that breaks the schema or is no valid time, a payload that is not an object, and a number written `-0` | `receipt-shape` |
| 9 | The profile `id` and `version` of **any** of the commitments is one you do not know | `unsupported-profile` |
| 10 | The rules of §3.1 | `receipt-inconsistent` |
| 11 | Time evidence and key events, with or without a receipt policy (§4.1), including too many of them | Registration record §10 |
| 12 | The signature does not verify | `signature-invalid` |

Rows 1, 3, 5, 11 and 12 are the registration's own rules. Strict JSON is as defined there: UTF-8, no repeated key, at most 64 levels deep, and no number with a fraction or an exponent. **In rows 1, 3 and 6, `duplicate-key` applies only to text that is otherwise well-formed JSON in UTF-8.** Text that is broken as well gets the other code of its row, wherever the repeated key stands (vectors `repeated-key-policy-not-json`, `repeated-key-bundle-not-json`, `repeated-key-payload-not-json`). A `timeEvidence` that is not a list is row 5, and more than 256 of them is row 11, although both are `envelope-shape` (`time-evidence-not-a-list`, `time-evidence-257`, `order-counts-then-evidence-count`). The vectors whose names begin with `order-` each have two faults.

Rows 1 and 2 are faults in the receiver's own files. They say nothing about the receipt, and a display must say so.

## 6. What a receipt does not say

Every receipt carries this fixed text, and any display of a receipt must show it:

> This receipt records its signer's statement that a comparison was run. It is not a clearance. A match is evidence for review. No match does not show that nothing was reused: files can be left out, code listed as common does not count, and the signer chose the settings that decide what counts as a match. Rerunning the comparison does not check the fingerprints; that needs the source files of both sides.

A display must also show, beside the counts:
- the files not covered, the other entries, `noMatchSuppressed` and `notCompared`;
- **every setting that differs from the expected ones,** with both values. If the receiver has given no expected settings, it must say so and show all the settings. `as-expected` is about the settings the signer states, and a display must say so;
- `referenceComplete`, always with its limit. For `true`: "Every file in the signer's reference catalogue could be read. Files left out of the catalogue are not known." For `false`: "Some files in the signer's reference catalogue could not be compared. Files left out of the catalogue are not known."

In particular, a receipt does not show:
- **that the code is clean.** `noMatch` means too little matching evidence under these settings. A signer can choose settings under which even identical files do not match, so compare them with the ones you expect (§5 step 3). The stated settings can themselves be false (§3.5);
- **that the result or the settings are true.** A signer can sign false counts (`signer-hides-match`), true counts from false fingerprints (`candidate-fingerprints-forged`) or settings that were not used (`stated-merge-gap-false`). Only a receiver who runs every step of §5 can check that these files, under these settings, give this result;
- **that the signer held or used the reference it names.** Anyone who has seen a commitment can copy it into a receipt of their own. The receipt shows only that the signer *names* it. Opening the reference and rerunning shows that the result fits it, not that the signer made the comparison;
- **that the whole reference was used.** `referenceComplete: true` covers only the files in the reference catalogue. Files the signer left out beforehand leave no trace in the receipt, the report or a rerun. Only someone who knows what the reference should contain can notice, by opening the catalogue;
- **what the reference is,** or that it was the right one. A signer can commit to an empty or irrelevant reference;
- **that no other check was made.** A signer can run several and hand over the best one;
- **which repository the commit is in.** A receipt names none, so it holds equally for a fork or copy that contains the same commit;
- **when the check ran.** `checkedAt` is a claim. Time evidence shows only that the signature existed no later than a given time;
- **authorship, originality, first creation, ownership or permission,** as in registration record §11.

A squash, rebase or merge makes a new commit, which needs a new receipt. This holds even when the files are identical, because the manifest contains the commit id.

## 7. Privacy

Receipts are private by default. This is what one reveals to whoever reads it:

| Value | Reveals |
| --- | --- |
| Manifest digest, commit id | Which commit was checked, to anyone who has the repository or can look the id up |
| File counts | The commit's size, how much of it was covered, and its links and submodules |
| Salted commitments | Nothing about the contents until opened. **The same reference commitment in two receipts shows that both name the same reference** |
| Settings, profile | The language profile, all extraction and matching values, and whether a suppression catalogue was used |
| Result counts | How many candidate files resemble the reference. **This is a fact about the reference.** `noMatchSuppressed` adds that some share common code with it |
| `referenceComplete` | Whether part of the reference catalogue could not be compared |
| Public key | Links all receipts signed with it |

**What a reader learns about the reference depends on what else they hold:**
- **The receipt alone** gives the counts, but not which code they are about.
- **The receipt and the candidate** show how many of its files resemble the reference. If only one file was compared, that is an exact answer about that file, for each mode.

**Opening a commitment reveals everything it covers:**
- The candidate catalogue tells a receiver who has the code nothing new about the reference.
- The report reveals the digests and ids of the reference files and the matched places.
- The reference catalogue reveals the whole catalogue. Treat it like source code.
- **An opening cannot be limited to one receipt.** Whoever gets the reference catalogue and its nonce can recognise that reference in every receipt that cites the commitment, past and future. To stop that for later receipts, make a new commitment.

**Probing.** Someone who can get receipts for code they choose can learn what the reference contains, one question at a time. This applies to a person who asks, to an agent, and to any automatic job:
- A job that signs a receipt on every push answers anyone who can push and read the receipts.
- Someone who can only read them can compare the counts from one commit to the next and learn which change resembles the reference.

A producer must therefore:
- not issue receipts on request to people who may not know the reference;
- give receipts only to named receivers, and not store them where everyone who can push or read the repository can read them;
- sign for commits chosen for handover, not for every push.

The [resolver threat model](resolver-threat-model.md) covers the wider risk.

**Evidence summaries are different.** A `traceweave-evidence-summary-draft-1` object holds plain catalogue and report digests. Do not send one with a receipt to someone who may not confirm the reference.

## 8. Relation to the report link and registrations

| | Report link (registration record §9) | Check receipt |
| --- | --- | --- |
| Says | This report's file is the registered file | The signer compared this commit, with this result |
| Signed | No | Yes |
| Names the commit | No | Yes |
| Shows the reference | The report's digests; the whole catalogue if opened | A commitment only |

They work together without a new field. If the reference was registered, the receipt copies the registration's `catalogue` object unchanged. Equal commitments then show that the receipt **names** the registered reference. They do not show that the receipt's signer held it or compared against it, because the commitment can be copied. Opening the reference and rerunning shows that the result fits it. A receiver who also gets the report can join it to the registration with a report link.

## 9. With A2A and CI

- **A2A.** A receipt travels as data beside the work. The Agent Card, the transport and a completed task add no trust to it; the receiver verifies it under their own receipt policy. The draft adds no operation to the adapter. The [consumer guide](../../spec/a2a-consumer.md) does not mention receipts yet. Adding them is a separate change.
- **CI identities: not in this version.** A receipt is signed with the signer's own key. A verifier must not accept a CI binding as a reason to trust a receipt, even if the CI check reports `verified`. That check never reads the predicate type, so a policy written for registrations would pass a receipt too. Before a later version allows it, all of these are needed:
  1. the CI verifier reads the predicate type and refuses one that the matching policy entry does not list. An entry without a list means registrations only;
  2. the CI identity policy, its schema and its vectors carry that list;
  3. a rule for who can read the receipts, since run artifacts are readable by more people than may know the reference (§7);
  4. a decision about pull requests, which the approved CI design refuses.
- **An own key used inside a CI job** is still an own key. The probing rules of §7 apply to that job, and the key is then a stored secret, which the CI design set out to avoid.
- **Storage.** Receipts are not committed to the repository or put in commit trailers.

## 10. Owner decisions, 2027-01-02

The owner approved all seven format decisions as recommended.

1. **A receipt names one whole commit,** through the existing git tree manifest, with the commit id readable and links and submodules counted (§3). Uncommitted work cannot have a receipt, and a squash or rebase needs a new one.
2. **Receipts may show that they name the same reference,** by citing one commitment for each version of the reference, never its content (§3.3, §7, §8). A receiver can then ask for "a check that names that reference". It does not prove that the signer used it. The cost is that receipts can be linked to each other. A signer who minds can make a fresh commitment.
3. **Everyone who has the receipt can read the counts, the number of covered files and every stated setting** that decides a match (§3, §3.1, §3.5). The counts are per mode, with matches hidden by the common-code list counted apart.
4. **Only a signer's own key may sign, for now.** CI signing waits until the four conditions of §9 are met.
5. **The notice in §6 is fixed, and there is no pass or fail field.** The text is signed into every receipt, so changing it later means a new version.
6. **One receipt covers one language,** always for the whole commit and the whole reference, with batches joined before signing. A report is at most 64 MiB and each catalogue at most 1 MiB (§3.4). **The cost:** This version suits small projects. The report limit allows at most about 250 files on each side per language, and the current checker's catalogue limit is reached much sooner, at very roughly 70 KB of code per side. Larger projects get no receipt that can be fully checked until those limits are raised.
7. **Trusting a key for registrations does not trust it for receipts.** A receiver keeps a separate trust policy file for receipts (§4.1).

## 11. Still open

- **RCPT.1:** a non-author review against its criterion. The vectors now leave out each required field in turn and have an untrusted key.
- **RCPT.3:** a second implementation should pass the vectors before the format is called stable.
- **RCPT.4:** a receiver's rerun, and wording for how tools display a receipt (the registration §11 list has no receipt lines).

The criteria are in the [roadmap](../../ROADMAP.md#feature-gates-2026-12-30).
