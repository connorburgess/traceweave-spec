# Remembered review decisions: format draft

Status: **proposed draft (`traceweave-review-decisions-draft-1`), 2027-01-02, revised after a non-author review. Not normative and not adopted. No tool reads or writes it until the owner approves the format (§10).** It changes no existing format.

Files: [schema](../../schemas/review-decisions.schema.json), [example with one decision of each kind](../../test-vectors/review-decisions/example.review-decisions.json), [vectors and checker](../../test-vectors/review-decisions/README.md).

## 1. Purpose and non-goals

A reviewer who sees the project check every week meets the same matches again. This list lets them write down what they decided about one match: it is vendored, it is their own earlier code, or they reviewed it, with a reason. The match then stays quiet until the decision ends, and returns when the matched lines change on either side.

**Quiet** means moved from the open matches to a list of matches with an earlier decision. It never means removed.

**Non-goals:**
- A decision is a reviewer's note. It is not a finding about copying, a licence, permission or who wrote the code, and there is no field for one.
- It does not change the comparison, its settings or its result.
- It is not a way to leave code out of the comparison. Excluding files is a separate choice, made when the check is run.

## 2. The list

### 2.1 Where it is

**There is one list, at one place: the file `traceweave-review-decisions.json` at the root of the repository.** A tool never searches for a list to use.

- It must be a regular file. A symbolic link is refused (`list-not-a-file`).
- Any other file of that name in the repository, in any folder and in any letter case, makes the check refuse the list (`second-list`). This also holds if there is none at the root. Two lists would leave open which one a reviewer approved.
- The version on another commit is read from the same path in Git. A list that was moved therefore counts as new.
- Every path in the list is relative to the root of the repository, also when only one folder is checked. Otherwise one entry could mean two files.

**The one exception is a private list.** The person who runs the check may name a list outside the repository instead, for a project whose readers must not see it (§9). A list in the repository is then a second list, and is refused. Nothing in Git speaks for a private list, so §5.2 does not apply, and every output says that a private list was used. If the checked folder is not in a repository, the list is at the root of that folder.

### 2.2 What it holds

Strict JSON in UTF-8, at most 4 MiB and 5,000 entries. Every object is closed: an unknown member is refused. A project with more matches than that has no way to note them all in this version.

| Member | Content |
| --- | --- |
| `decisionsVersion` | `traceweave-review-decisions-draft-1` |
| `notice` | A fixed text, so that anyone who opens the file reads what an entry does not show |
| `decisions` | The entries. No two may be about the same match (§3) |

Each entry:

| Member | Content |
| --- | --- |
| `project.path` | One file. Compared character by character: no change of letter case or Unicode form. A file whose name is not valid UTF-8 cannot be named |
| `project.lines` | First and last matched line when the decision was made. A help for the reader, never used to decide whether the entry fits |
| `project.linesSha256` | SHA-256 of the matched lines in the project |
| `reference.linesSha256` | SHA-256 of the matched lines in the reference |
| `decision` | One of the three kinds below |
| `decidedBy` | A handle the reviewer chose. Self-declared. Not an email address |
| `decidedAt` | When they say they decided, in UTC, to the second |
| `expiresAt` | End date, in the same form. Required. The decision no longer counts from that second on |

| Kind | The reviewer says | Members | Ends after at most |
| --- | --- | --- | --- |
| `vendored-dependency` | These lines come from this package | `package.name`, `package.version` | 1,096 days |
| `own-origin` | These lines are our own earlier code | `repositoryCommit`, optional | 1,096 days with a commit, 366 without |
| `reviewed` | I looked at this match, and this is why I set it aside | `reason` | 366 days |

**Every decision ends.** A true claim stays true while the lines stay the same, but so does a wrong one. Without an end date nobody would look at it again. Own code without a commit has nothing anyone can check, so it ends sooner.

A tool that writes the list sorts the entries by path, then by project digest, then by reference digest, and uses an indent of 2 and one final line feed. It leaves the other entries exactly as they are, because any edit makes an entry a new decision (§5.2). A reader accepts any order.

### 2.3 The text rules

**The reason** is one line of 10 to 300 Unicode characters, of which at least 10 are not spaces. Only `reviewed` has it, so free text appears only where it is needed. It must not hold source code, secrets, personal data, file names of the reference, or a verdict.

A checker refuses what it can recognise. In a reason, after runs of spaces are made one:
- these words as whole words in any letter case: "cleared", "clearance", "approved", "approval", "permitted", "authorised", "licensed", "unlicensed" (each also in its other spelling), and every word that starts with "infring", also after "non";
- "copy" or "copied" straight after "not", "never" or a short form such as "wasn't", also with "been" or "a" between them;
- anything of the form of an email address;
- an unbroken string of letters, digits and `+ / = _ -` that has 32 characters, or 20 with both a letter and a digit. Keys, tokens and digests look like that;
- a matched line of 16 or more characters, or the file name of the matched reference file. A tool can see this only when it has the match, so it is an outcome of the one decision (§4).

In a package name or version it refuses 32 unbroken letters, digits or underscores (`package-not-allowed`). In every text of the list, paths included, it refuses characters that are invisible or reorder text: the Unicode categories Cc, Cf, Cs, Co, Zl and Zp, and the four blank Hangul fillers U+115F, U+1160, U+3164 and U+FFA0. Which characters belong to a category can depend on the Unicode version of the tool.

**These rules catch shapes and words, not meaning.** A short password, one paraphrased line of code, a personal name or a verdict in other words passes. So a person must read every reason. The word rule can also refuse a harmless sentence, which then needs other words.

## 3. What a decision covers

**A decision covers one match: one file path, the matched lines in the project and the matched lines in the reference.** All three must fit.

A `linesSha256` is the SHA-256 of the exact bytes from the start of the first matched line to the end of the last, its line feed included if it has one. Nothing is normalized. It is a plain digest of a piece of text, so anyone with the lines can recompute it with a standard tool. A line ends with a line feed (0x0A) and with nothing else. What follows the last line feed is a line unless it is empty.

### 3.1 What one match is

**A match is one place, in one project path, against one reference file.** Every count in every output counts these, with or without a list.

**First and last line.** The comparison finds regions in two modes. For each pair of files:
1. take the regions of both modes, in lines;
2. join two regions that overlap on both sides, meaning that they share at least one line in the project and at least one in the reference. The joined region runs from the lower first line to the higher last line on each side;
3. repeat until no two regions overlap on both sides. The result is the same in any order;
4. **only then** narrow the result to changed lines: a match belongs to the view of a change if at least one of its project lines was added or edited.

Joining first gives a match the same lines in the whole-project view and in the view of a change. A decision made in one therefore fits in the other. It does not change which matches the view of a change lists, because the joined lines on the project side have no gaps. Joining after narrowing, as a tool might do to save work, can lose the first or last lines (case `same-lines-in-both-views`).

**Identical files.** A tool may compare files with the same bytes once and show them together. Before it applies decisions or counts, it must treat each project path as its own match. A decision for `vendor/m.go` then covers that file only, whichever path the tool names first. A new copy at `aaa/m.go` is open. Reference files with the same bytes stay one match, and the output names all of them.

### 3.2 What brings a match back

| Change | Result |
| --- | --- |
| Any byte of the matched lines, on either side: code, a name, a comment, indentation, line endings | Returns |
| The match grows or shrinks, also because settings or the common-code list changed | Returns |
| The project file is renamed or moved, or the lines or the whole file are copied to another path | The match at the new path is open |
| An edit right beside the match | Can return: it can move the first or last matched line |
| The same project lines now match at a second place in the same file | Both are open |
| The end date passes | Returns |
| An edit well away from the match, in either file, so the matched lines only move | Stays quiet |
| The reference file is renamed, or a second reference file holds the same lines | Stays quiet; each match is listed with its current reference file. **Nothing marks the second one as new:** "vendored from package X" then also covers a match with a file added to the reference later |

**A cosmetic edit brings the match back too.** That costs a second look at a change that may not matter. The alternative, comparing fingerprints, would keep a match quiet after every name in it was changed.

A Windows checkout that converts line endings has other bytes, so decisions made elsewhere do not fit there.

### 3.3 No wildcard

An entry names one file. `*`, `?` and brackets stand for themselves, because real file names contain them (`app/[id]/page.tsx`). A folder name covers nothing.

A vendored folder therefore needs one entry for each match in it, which can be hundreds in one change. A tool may write many entries from one command, but each match is then a visible block in the change, and a file added to the folder later is not covered. A pattern would hide it. A reviewer who wants a whole folder left out can exclude it from the check, which must then say how many files were left out.

## 4. When a decision does not count

Every decision gets one of these outcomes. The first that applies is reported.

| Outcome | Meaning |
| --- | --- |
| `proposed-in-change` | The change adds or edits it: the list on the merge base does not hold it in this form (§5.2) |
| `not-on-base-branch` | The merge base has it, but the tip of the base branch does not (§5.2) |
| `file-not-checked` | This check did not read the file: it was not in the change, was excluded, or does not exist |
| `reference-lines-changed` | The project lines still match, but other reference lines |
| `project-lines-changed` | The reference lines still match, but other project lines |
| `no-such-match` | The file was read, and no match in it has either side's lines |
| `several-places` | The lines match at more than one place in the file |
| `pair-undecided` | The match is listed, but the check could not finish comparing this pair of files |
| `reason-discloses` | The reason repeats a matched line or names the reference file |
| `dated-in-future` | `decidedAt` is later than the time of the check |
| `expired` | `expiresAt` is not later than the time of the check |
| `lines-new-in-change` | On the merge base the file did not hold the matched lines (§5.2) |
| `history-missing` | The history that is present does not show when the decision was added (§5.3) |
| `lines-not-there-when-added` | When the decision was added, the file did not hold the matched lines (§5.3) |
| `applies` | The match is quiet |

The first two come first for a reason. Otherwise someone could put a guessed reference digest in a pull request and read from the outcome whether the guess is right.

The time of the check is the clock of the machine that runs it, in UTC, and the report shows it. Otherwise two runs on the same files could differ without a visible cause.

**A list that breaks a rule of §2 is refused as a whole.** Nothing is quiet, every match is open, and the page says why. A half-read list could hide which decisions counted. The codes are `second-list`, `list-not-a-file`, `list-too-large`, `list-not-json`, `duplicate-key`, `list-shape`, `expiry-out-of-range`, `package-not-allowed`, `reason-not-allowed` and `duplicate-binding`, and those of §6.

## 5. Keeping real matches visible

The main risk is that a decision hides something real. Every output follows these rules, including a page, a JSON file, a job summary and a message to a coding agent.

### 5.1 What every output shows

1. **The total comes first,** with its parts: "12 matches: 9 open, 3 with an earlier decision". An output with quiet matches must never say "no match".
2. **Every quiet match is listed** with its path, its current lines, the reference file as the output shows it elsewhere, the kind, who decided, when, until when, and the package, commit or reason. If a page shortens the list it gives the count, and the JSON file has all of them.
3. **Every decision that does not count is listed** with its outcome. `file-not-checked` may be a count, except for a decision the change touches.
4. **Every decision the change adds, edits or removes is named in full** (§5.4).
5. **A pair of files that the check could not decide stays open,** and so does every match listed in it.
6. **A look is suggested** while any match is open, any pair is undecided, the change touches any decision, a signature was removed, the base list could not be read, or the list was refused.
7. **Decisions are shown as the reviewer's words.** Write "noted by reviewer-a", never a bare "reviewed". No output turns a decision into "cleared", "licensed" or "not copied".

The exit code of a completed check does not depend on matches (CHK.3), and it must not depend on decisions.

### 5.2 A change cannot quiet its own matches

In the view of a change, a decision counts only if **all three** hold:

1. **It is in the list on the merge base,** the commit the changed lines are measured from. So the change did not add or edit it.
2. **It is in the list on the tip of the base branch.** So the base branch shows it now. This stops two cases. A decision can sit on a merge base inside a merged branch that added it and took it out again, so that the base branch never showed it. And it can have been withdrawn after this branch began.
3. **On the merge base, the file at that path already holds exactly the matched lines,** as whole lines next to each other, at any position. So the change did not bring the lines.

"In the list" means the same entry with every member unchanged. A new end date or corrected line numbers make it a new decision. A list that is missing or refused on either commit holds no decisions.

Because of rule 3, a match that a change touches is nearly always open, whatever the list says. The exception is lines that only moved within their file.

### 5.3 What a decision must have seen

**When a decision was added to the main line, the named file must have held exactly the matched lines.** If not, the decision never covers anything (`lines-not-there-when-added`). Otherwise one pull request could plant a decision for a file that does not exist yet, and a second could bring the copy. Rule 3 above keeps the match open in the second pull request. Without this rule it would fall quiet once that is merged.

A tool finds the commit as follows. It starts at the tip of the base branch, or at `HEAD` when the whole project is checked, and follows first parents only. It goes back while each commit's list holds the same entry. The last such commit added the decision, and the file is read from that commit. Only commits that changed the list need to be read.

- If one change brings both the lines and the decision, the merged commit holds both, and the decision counts afterwards. The page of that change showed the match as open, with the decision beside it.
- A planted decision can still be accepted once the lines are there: edit it, for example with a new `decidedAt`, in a change of its own. That is a new decision, and its page shows the match.
- If the clone is too shallow to show the commit, the decision does not count (`history-missing`), and the output says how to fetch more.
- A decision that is not committed yet counts in a check of the whole project, if it fits.

**This shows that the lines were there, not that they matched.** The reference is not in Git. If it did not hold the lines when the decision was added, the page of that change said so (`no-such-match`), but no later check can tell.

### 5.4 A change to the list is never empty

The output of a change names **every** decision the change adds, edits or removes: the whole entry, before any shortening of other lists. This holds when nothing else changed, when the file is not part of the change, and when the list itself was deleted. A look is suggested for each.

For an added or edited one it also shows:
- what would apply after the merge (`ifMerged`, with the outcomes from `file-not-checked` to `expired`), and the lines where its match is now. To know this, the tool also compares the files these decisions name. Their matches do not count as matches of the change;
- a warning when `project.lines` are not the lines of that match. The digest decides what is covered, so wrong line numbers would mislead the person who approves.

If reference names are hidden, both are left out. They would answer a guess about the reference, as in §4.

The output is needed because the diff on a hosting site is not enough: it can fold a long file, and a setting in the repository can fold this one.

If the base list cannot be read, the output says so, and every decision then appears as added. If the new list is refused, the output gives the cause, and does not report the old decisions as removed.

### 5.5 What Git can show, and what is only a convention

**From the commits it is given, a tool can establish:**
- which decisions a change adds, edits or removes;
- whether a decision is on the merge base and on the tip of the base branch;
- whether the file held the lines on the merge base, and in the commit that added the decision on the main line.

**It cannot establish any of this:**

| Case | What happens |
| --- | --- |
| Who approved a change, or that anyone read the page | Only the hosting site knows. Who may merge, and who must approve a change to the list, are settings of the repository, for example a code-owner rule |
| **Direct push** to the base branch | The decision counts from the next check, if its file held the lines. No page of a change was ever shown |
| **Rewritten history** on the base branch | The tool sees only the new history. One that puts the decision after the lines looks like an honest one |
| **Fork** | The owner of a fork controls its base branch, its list and the way the check is run. Only a run in the target repository, against its base branch, means anything there |
| **Squash merge** | The base branch gets one commit with the net change, which is the simplest case. A branch that goes on after its own squash merge sees its decisions as proposed until it takes in the base branch |
| **Rebase or fast-forward merge** | The branch's own commits become the main line. A decision committed before its lines is then treated as planted. Put both in one commit, or the decision later |
| **A merge with its parents swapped** | First parents then follow the other branch. The rule on the lines still holds, for a history the base branch did not show |
| **Whole-project check** | It has no base, so it cannot tell a merged decision from one just typed. It applies §5.3 and must say: "Decisions were counted without checking that they were merged." A check of a pull request should always be given the base |

So these rules stop a contributor who can only open pull requests. They do not stop someone who can push to the base branch, or a reviewer who merges without reading. The tool must come from a trusted installation, and the base branch, a private list and the list of reviewers (§6) from the person who runs it, never from the change.

## 6. Signature (optional)

Without a signature, `decidedBy` is only a name in a file. In a hosted repository, the pull request shows which account added the entry, and that is often enough. The author name in a git commit alone proves nothing. When the list goes to someone outside, a signature shows more.

**Nothing new is signed.** The signature is an ordinary [registration](../../spec/registration-record.md) of the list file, kept beside it as `traceweave-review-decisions.bundle.json`. It has one subject, named `traceweave-review-decisions.json`, whose digest is that of the file's exact bytes. Signature rules, key events and time evidence are those of the registration record.

**Whose signature counts is the receiver's choice.** They keep a separate policy file in the [existing format](../../spec/trust-policy.md), listing only the keys of people whose decisions they accept. The policy they use for registrations must not be used instead: trusting someone to register files is not trusting their review. **Naming reviewers makes a signature required.** The policy must come from outside the checked repository, or a change could name its own reviewers.

| Situation | Result |
| --- | --- |
| No signature, and reviewers were named | Refused, `signature-missing` |
| No signature, and no reviewers were named | The list is used and reported as unsigned. If the list on the merge base was signed, the output says that the change removed the signature, and suggests a look |
| The signature does not verify | Refused, `signature-invalid` |
| The list was edited after signing, or another file was signed | Refused, `signature-of-other-list` |
| Valid, by a key not in the receiver's policy | Refused, `signer-not-trusted` |
| Valid, and no reviewers were named | The list is used, and the signer is reported as not checked |
| The policy cannot be read | Refused, `reviewers-invalid` |

A signature shows that the holder of a key signed this exact list. It does not show that each decision is right, that the signer made each one, or that `decidedBy` is a true name. Every edit needs a new signature over the whole list, and a checkout that converts line endings breaks it, so the list should be exempt from conversion. To honour a withdrawn reviewer key, the receiver supplies its key event as for any registration. This version has no signature for a single entry.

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

The list holds no source code and no reference file name. Its existence still says a lot. Everyone who can read it learns:

| Value | Shows |
| --- | --- |
| An entry | That these project lines match something in the reference, and how many lines |
| Two equal digests | **The reference's text for these lines.** It is the project's text, which the reader has |
| Two different digests | That the reference has a near copy. The reader can often **work out the rest by trying**: change one name or one number in the project's lines, hash, and compare. Nothing limits how often they try |
| A changed entry | That the lines changed on one side, and when it was noted |
| Package, commit, reason | What the reviewer wrote |
| `decidedBy`, `decidedAt` | Who reviews, and when |

**Git keeps all of this.** A removed entry stays in the history, and everyone who can read the repository later can read it too, also if it is made public years from now.

**So the list belongs in a private repository whose readers may know all this, and never in a public one.** For a public project, or one that may become public, use a private list (§2.1). The price is that a pull request does not show its changes, and that §5.2 to §5.4 do not apply: whoever keeps that list must look after it.

The outputs of a check need the same care. Someone who can open pull requests and read the page can test guesses, which is why §4 and §5.4 hold back answers about an unmerged decision when reference names are hidden. Once a decision is merged, its outcome is an answer.

A salted digest would stop the guess only if the salt were kept out of the list, in one more private file that every checking machine needs. It would still show that the lines match something. This draft does not add it (§10, question 5).

## 10. Decisions for the owner

A "note" here is a decision in the list. Questions 8 and 9 are mostly technical.

1. **May a note hold only while the matched lines on both sides stay exactly the same?** Reformatting the code, or sometimes editing right beside it, brings the match back for a second look. Recommended: yes. Holding on to whole files is stricter, but a match would return after every edit anywhere in either file.
2. **Should a note count only after it is merged, and only if the file already held those lines at that time?** Merging then means accepting the note. A note written before its code arrives never counts. Anyone who can merge can quiet a match; the tool shows this but cannot prevent it. Recommended: yes.
3. **Should each note cover one match in one file, never a whole folder?** A tool can write many notes at once, and a new copy elsewhere is never covered. A large vendored folder can mean hundreds of entries in one change. Recommended: yes.
4. **Should every note end?** After one year for "reviewed" and for own code without a commit, and after three years for vendored code and for own code with a commit. Without an end, a wrong note stays for as long as the lines do. Recommended: yes.
5. **May the list be kept in the project's repository?** Everyone who can read it, now or later in its history, learns which lines match your private code. Where the copy is exact, they have that text. Where it is nearly exact, they can often work out the rest by trying. Recommended: yes for private repositories, no for public ones. A public project keeps a private list outside the repository, and its changes then do not show in a pull request.
6. **May the list stay unsigned?** A signature is optional. If you name reviewers, an unsigned list is refused. Recommended: yes.
7. **Is a reviewer's word enough, shown as their word?** For vendored code that is a package name and version. Own code should name the commit it came from; without one, the note ends after one year instead of three. Recommended: yes. Evidence goes into a review packet.
8. **Are the limits on the written reason right?** One line, only for "reviewed". The tool refuses some words, such as "cleared", "approved" and "licensed", and text that looks like a key. It cannot catch everything, so a person must read each reason. Recommended: yes, agreed unless you object.
9. **Should one bad entry make the whole list unusable?** One typing mistake or merge conflict makes every match show again until it is fixed. Recommended: yes, agreed unless you object.

## 11. Before adoption

The owner's decisions above, a non-author recheck of this revision, and wording for how the tools show open and quiet matches. The project check must meet the rules of §3.1 before it can apply decisions.
