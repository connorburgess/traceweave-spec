# Remembered review decisions: format draft

Status: **proposed draft (`traceweave-review-decisions-draft-1`), 2027-01-02. Not normative and not adopted. No tool reads or writes it until the owner approves the format (§10).** It changes no existing format.

Files: [schema](../../schemas/review-decisions.schema.json), [example with one decision of each kind](../../test-vectors/review-decisions/example.review-decisions.json), [vectors and checker](../../test-vectors/review-decisions/README.md).

## 1. Purpose and non-goals

A reviewer who sees the project check every week meets the same matches again. This list lets them write down what they decided about one match: it is vendored, it is their own earlier code, or they reviewed it, with a reason. The match then stays quiet, and returns when the matched lines change on either side.

**Quiet** means moved from the open matches to a list of matches with an earlier decision. It never means removed.

**Non-goals:**
- A decision is a reviewer's note. It is not a finding about copying, a licence, permission or who wrote the code, and there is no field for one.
- It does not change the comparison, its settings or its result.
- It is not a way to leave code out of the comparison. Excluding files is a separate choice, made when the check is run.

## 2. The list

One JSON file, strict JSON in UTF-8, at most 4 MiB and 5,000 entries. Every object is closed: an unknown member is refused.

| Member | Content |
| --- | --- |
| `decisionsVersion` | `traceweave-review-decisions-draft-1` |
| `notice` | A fixed text, so that anyone who opens the file reads what an entry does not show |
| `decisions` | The entries. No two may be about the same match (§3) |

Each entry:

| Member | Content |
| --- | --- |
| `project.path` | One file, relative to the checked project folder |
| `project.lines` | First and last matched line when the decision was made. A help for the reader, never used to decide whether the entry fits |
| `project.linesSha256` | SHA-256 of the matched lines in the project |
| `reference.linesSha256` | SHA-256 of the matched lines in the reference |
| `decision` | One of the three kinds below |
| `decidedBy` | A handle the reviewer chose. Self-declared. Not an email address |
| `decidedAt` | When they say they decided, in UTC |
| `expiresAt` | End date. Required for `reviewed`, at most 366 days after `decidedAt`. Optional for the other kinds |

| Kind | The reviewer says | Members |
| --- | --- | --- |
| `vendored-dependency` | These lines come from this package | `package.name`, `package.version` |
| `own-origin` | These lines are our own earlier code | `repositoryCommit`, optional |
| `reviewed` | I looked at this match, and this is why I set it aside | `reason` |

### 2.1 The reason

One line of 10 to 300 characters. Only `reviewed` has it, so free text appears only where it is needed. It must not hold source code, secrets, file names of the reference, or a verdict.

A checker refuses what it can recognise:
- control characters, line breaks, and characters that are invisible or reorder text;
- an unbroken string of 32 or more letters, digits or `+ / = _ -`, which is the shape of a key, token or digest;
- the words "cleared", "clearance", "licensed", "unlicensed", "not copied", "not a copy", "no infringement" and "non-infringing";
- a repeated matched line of 16 or more characters, which it can only see when it has the match.

**These rules catch shapes and words, not meaning.** A short password, a paraphrased line of code or a verdict in other words passes. The person who writes or approves the change must still read the text. The word rule can also refuse a harmless sentence, which then needs other words.

## 3. What a decision covers

**A decision covers one match: one file path, the matched lines in the project and the matched lines in the reference.** All three must fit.

A `linesSha256` is the SHA-256 of the exact bytes from the start of the first matched line to the end of the last, its line feed included if it has one. Nothing is normalized. It is a plain digest of a piece of text, so anyone with the lines can recompute it with a standard tool.

The match is a place as the project check lists it, which may join several overlapping regions. A tool must work out its first and last line from all regions of the file pair, **before** it narrows the result to changed lines. Otherwise the same match could have other lines in the whole-project view than in the view of a change, and a decision made in one would not fit in the other.

### 3.1 What brings a match back

| Change | Result |
| --- | --- |
| Any byte of the matched lines, on either side: code, a name, a comment, indentation, line endings | Returns |
| The match grows or shrinks, also because settings or the common-code list changed | Returns |
| The project file is renamed or moved, or the lines are copied to another file | The match at the new path is open |
| The same project lines now match at a second place in the same file | Both are open |
| The end date passes | Returns |
| Lines elsewhere in either file change, so the matched lines only move | Stays quiet |
| The reference file is renamed, or a second reference file holds the same lines | Stays quiet; each match is listed with its current reference file |

**A cosmetic edit brings the match back too.** That costs a second look at a change that may not matter. The alternative, comparing fingerprints, would keep a match quiet after every name in it was changed.

A Windows checkout that converts line endings has other bytes, so decisions made elsewhere do not fit there.

### 3.2 No wildcard

An entry names one file. `*`, `?` and brackets stand for themselves, because real file names contain them (`app/[id]/page.tsx`). A folder name covers nothing.

A vendored folder therefore needs one entry for each match in it. A tool may write many entries from one command, but each match is then a visible block in the change, and a file added to the folder later is not covered. A pattern would hide it. A reviewer who wants a whole folder left out can exclude it from the check, which must then say how many files were left out.

## 4. When a decision does not count

Every decision gets one of these outcomes. The first that applies is reported.

| Outcome | Meaning |
| --- | --- |
| `file-not-checked` | This check did not read the file: it was not in the change, was excluded, or is gone |
| `reference-lines-changed` | The project lines still match, but other reference lines |
| `project-lines-changed` | The reference lines still match, but other project lines |
| `no-such-match` | The file was read, and no match in it has either side's lines |
| `several-places` | The lines match at more than one place in the file |
| `reason-quotes-source` | The reason repeats a matched line |
| `dated-in-future` | `decidedAt` is later than the time of the check |
| `expired` | `expiresAt` is not later than the time of the check |
| `proposed-in-change` | The decision is not on the base commit (§5.2) |
| `applies` | The match is quiet |

The time of the check is an input, and the report shows it. Otherwise two runs on the same files could differ without a visible cause.

**A list that breaks a rule of §2 is refused as a whole.** Nothing is quiet, every match is open, and the page says why. A half-read list could hide which decisions counted. The codes are `list-too-large`, `list-not-json`, `duplicate-key`, `list-shape`, `expiry-out-of-range`, `reason-not-allowed` and `duplicate-binding`, and those of §6.

## 5. Keeping real matches visible

The main risk is that a decision hides something real. Every output follows these rules, including a page, a JSON file, a job summary and a message to a coding agent.

### 5.1 What every output shows

1. **The total comes first,** with its parts: "12 matches: 9 open, 3 with an earlier decision". An output with quiet matches must never say "no match".
2. **Every quiet match is listed** with its path, its current lines, the reference file as the output shows it elsewhere, the kind, who decided, when, and the package, commit or reason. If a page shortens the list it gives the count, and the JSON file has all of them.
3. **Every decision that does not count is listed** with its outcome. `file-not-checked` may be a count.
4. **Undecided file pairs stay open.** A decision never covers a pair that the check could not decide.
5. **A look is suggested** while any match is open, any pair is undecided, or the list was refused.
6. The reason is shown as the reviewer's words, never as the tool's. No output turns a decision into "cleared", "licensed" or "not copied".

The exit code of a completed check does not depend on matches (CHK.3), and it must not depend on decisions.

### 5.2 A change cannot quiet its own matches

**With a base commit, only a decision that is already on the base counts, unchanged.** One that the change adds or edits is reported as `proposed-in-change`, next to the match, which stays open. The base is the merge base that the changed lines are measured from. The decision counts from the first check after the change is merged. Without this rule a pull request could bring copied code and the entry that hides it.

The output also says how many decisions the change adds and removes. An edit counts as one of each. If the base list cannot be read, no decision counts.

A check of the whole project has no base, so it cannot tell a merged decision from one just typed. It counts every fitting decision in the file it was given.

**This works only if the list is kept in the repository** and the tool is run from a trusted installation, as the project check already asks. Whoever can change the base branch can add decisions. Who must approve a change to the file is a repository setting, for example a code-owner rule. This format does not enforce it.

## 6. Signature (optional)

Without a signature, `decidedBy` is only a name in a file. In a hosted repository, the pull request shows which account added the entry, and that is often enough. The author name in a git commit alone proves nothing. When the list goes to someone outside, a signature shows more.

**Nothing new is signed.** The signature is an ordinary [registration](../../spec/registration-record.md) of the list file, kept beside it: one subject, named `review-decisions.json`, whose digest is that of the file's exact bytes. Signature rules, key events and time evidence are those of the registration record.

**Whose signature counts is the receiver's choice.** They keep a separate policy file in the [existing format](../../spec/trust-policy.md), listing only the keys of people whose decisions they accept. The policy they use for registrations must not be used instead: trusting someone to register files is not trusting their review.

| Situation | Result |
| --- | --- |
| No signature | The list is used and reported as unsigned. If the receiver requires one: refused, `signature-missing` |
| The signature does not verify | Refused, `signature-invalid` |
| The list was edited after signing, or another file was signed | Refused, `signature-of-other-list` |
| Valid, by a key not in the receiver's policy | Refused, `signer-not-trusted` |
| Valid, and no policy was given | The list is used, and the signer is reported as not checked. If a signature is required: refused, `reviewers-not-supplied` |
| The policy cannot be read | Refused, `reviewers-invalid` |

A signature shows that the holder of a key signed this exact list. It does not show that each decision is right, that the signer made each one, or that `decidedBy` is a true name. Every edit needs a new signature over the whole list. This version has no signature for a single entry.

## 7. What is reused and what is new

| Part | Source |
| --- | --- |
| Kind names `vendored-dependency` and `own-origin`, and the shapes of digest, commit and version | [Review packet](../../spec/catalogue-report.md) §6.9, by reference in the schema |
| Signature, signer trust, time | Registration record and trust policy, unchanged |
| **New** | The list, the binding to matched lines, the kind `reviewed`, and who, when and until when |

Review packets could not be used as they are:

| A review packet | Why it does not fit here |
| --- | --- |
| Names a report by `bodySha256` and a region by its first seed | Both change when unrelated code changes: the body covers all files of a comparison, and a seed is a position in the file. A decision would be lost on nearly every run. A match in the project check may also join several regions |
| Binds to the digest of the whole file | One edit anywhere in the file would bring the match back (§10, question 1) |
| Needs the upstream file's digest and an archived licence text for a vendored file | Right for a rights review, too much for a weekly check. Here the package is a claim with nothing behind it |
| Needs a commit for own code, and a `side` | The commit is optional here. The claim is about the lines both sides share, so there is no side |
| Refuses capital letters and `@` in a package name | npm scopes and many Go modules use them |
| Allows no free text, name or date | `reviewed` needs all three |
| Has a kind `historical-copy` | Left out. It records a licence in force at a commit, which a packet does better |

A review packet stays the stronger record. Someone who needs the evidence behind a decision writes a packet for the same match. This version has no link between the two.

## 8. The folder for a second reviewer

The planned command gathers what is needed to check the decisions again: the report, this list with any signature, and the matched lines of both sides, each in a file named by its SHA-256. Anyone can then recompute the digests and read exactly the lines the reviewer decided about. It needs no new format, and is work for the tools.

**That folder contains source code from the reference.** The command must say so, write it outside every checkout, and leave it out of anything it uploads.

Checking the folder again shows that the decisions fit these lines. It does not show that the decisions are right, or that the folder holds every match; that needs the comparison to be run again.

## 9. Privacy

The list holds no source code and no reference file name. Anyone who can read it learns:

| Value | Shows |
| --- | --- |
| An entry | That these project lines match something in the reference |
| `reference.linesSha256` | Whether the matched lines are byte for byte the same on both sides. Someone who guesses the exact reference lines can confirm the guess |
| Package, commit, reason | What the reviewer wrote |
| `decidedBy`, `decidedAt` | Who reviews, and when |

Readers of the repository therefore learn which lines resemble the reference. **If they may not know that, the list does not belong in the repository.** It can be kept beside the reference instead, but then a pull request does not show its changes and §5.2 cannot work.

A salted digest would stop the guess only if the salt were kept out of the list, in one more private file that every checking machine needs. It would still show that the lines match something. This draft does not add it (§10, question 5).

## 10. Decisions for the owner

1. **What does a decision hold on to?** Recommended: the exact matched lines on both sides and the project file's path. The alternative is both whole files. It is stricter, but a match would return after every edit anywhere in either file, and people stop reading what returns for no reason.
2. **May a pull request quiet its own matches?** Recommended: no. A new or edited decision is shown beside the open match and counts only after the merge.
3. **May one entry cover a folder?** Recommended: no, never. A tool can write one entry for each match in a folder.
4. **Must a decision end?** Recommended: yes for "reviewed with a reason", after at most 366 days. Optional for vendored and own code, because those stay true while the lines stay the same.
5. **May the list be kept in the project's repository, with a plain digest of the reference lines?** Recommended: yes, for repositories whose readers may know which lines resemble the reference. Others keep it beside the reference and lose the view in the pull request.
6. **Must the list be signed?** Recommended: no. A signature is optional, uses the existing registration, and a receiver can require one.
7. **Is a package name and version enough for vendored code, with an optional commit for own code?** Recommended: yes. It is a claim and is shown as one. Evidence goes into a review packet.
8. **Are the rules for the reason right?** One line, 10 to 300 characters, only for "reviewed", with a short list of refused words. Recommended: yes, knowing that they catch words and not meaning.
9. **Should one bad entry make the whole list unusable?** Recommended: yes. All matches are then open and the page says why.

## 11. Before adoption

The owner's decisions above, a non-author review, and wording for how the tools show open and quiet matches. The project check must also meet the rule on first and last lines in §3.
