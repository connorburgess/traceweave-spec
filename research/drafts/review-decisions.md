# Remembered review decisions: format draft

Status: **proposed draft (`traceweave-review-decisions-draft-1`), 2027-01-03, revised after a non-author review and two rechecks. Not normative and not adopted. No tool reads or writes it until the owner approves the format (§10).** It changes no existing format.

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

If the checked folder is not in a repository, the list is at the root of that folder.

#### 2.1.1 The private list

**The one exception is a list outside the repository, which the person who runs the check names.** It is for a project whose readers must not see the list (§9). The tool enforces this:
- the named file must not lie in the repository, also not under another name or through a link (`private-list-in-repository`);
- if the repository has a list, now, on the merge base or on the tip of the base branch, the private one is refused (`second-list`). A project that changes over to a private list first removes the other one in a change of its own;
- **if the change deletes the repository's list, the output names every decision that goes with it** and suggests a look (§5.4), although a private list is named;
- every output says that a private list was used, with its SHA-256 and its number of entries, so that a swapped list can be noticed;
- a match the change brings is open, whatever the private list says (rule 3 of §5.2). After the merge, the private list covers it. Rules 1 and 2 and the history rule of §5.3 do not apply, because Git does not hold the list.

**The tool cannot tell who named the list.** A pull request that controls the configuration of its own check can write a list elsewhere on the machine and name that one. It could also fake the whole page, but a list looks more innocent. So the project must configure this:
- the option, the list and the configuration of the job come from the base branch or from a protected setting, never from the change;
- no step that runs the project's own code, before or during the check, can write to the list. The safest way is a separate job that runs nothing from the change;
- a run for a fork does not get the list.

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

In a package name or version it refuses 32 unbroken letters, digits or underscores (`package-not-allowed`). A version that is exactly a 40-character commit id is allowed. In every text of the list, paths included, it refuses characters that are invisible or reorder text: the Unicode categories Cc, Cf, Cs, Co, Zl and Zp, and the four blank Hangul fillers U+115F, U+1160, U+3164 and U+FFA0. Which characters belong to a category can depend on the Unicode version of the tool.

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

A Windows checkout that converts line endings has other bytes than Git stores, so decisions do not fit there.

### 3.3 No wildcard

An entry names one file. `*`, `?` and brackets stand for themselves, because real file names contain them (`app/[id]/page.tsx`). A folder name covers nothing.

A vendored folder therefore needs one entry for each match in it, which can be hundreds in one change. A tool may write many entries from one command, but each match is then a visible block in the change, and a file added to the folder later is not covered. A pattern would hide it. A reviewer who wants a whole folder left out can exclude it from the check, which must then say how many files were left out.

## 4. When a decision does not count

Every decision gets one of these outcomes. The first that applies is reported.

| Outcome | Meaning |
| --- | --- |
| `proposed-in-change` | The change adds or edits it: the list on the merge base does not hold it in this form (§5.2) |
| `base-branch-unknown` | The check was not given a branch, so the tip is not known (§5.2) |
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
| `match-new-in-change` | On the merge base, the check does not find this match (§5.2) |
| `match-missing-in-history` | Some commit lists the decision, and the check does not find this match there (§5.3) |
| `history-missing` | The clone does not hold the whole history, or it has a grafts file (§5.3) |
| `history-not-finished` | The tool reached a time or size limit before it had checked the whole history (§5.3) |
| `applies` | The match is quiet |

`proposed-in-change` comes first for a reason. Otherwise someone could put a guessed reference digest in a pull request and read from the outcome whether the guess is right.

The time of the check is the clock of the machine that runs it, in UTC, and the report shows it. Otherwise two runs on the same files could differ without a visible cause.

**A list that breaks a rule of §2 is refused as a whole.** Nothing is quiet, every match is open, and the page says why. A half-read list could hide which decisions counted. The codes are `second-list`, `private-list-in-repository`, `list-not-a-file`, `list-too-large`, `list-not-json`, `duplicate-key`, `list-shape`, `expiry-out-of-range`, `package-not-allowed`, `reason-not-allowed` and `duplicate-binding`, and those of §6.

## 5. Keeping real matches visible

The main risk is that a decision hides something real. Every output follows these rules, including a page, a JSON file, a job summary and a message to a coding agent.

### 5.1 What every output shows

1. **The total comes first,** with its parts: "12 matches: 9 open, 3 with an earlier decision". An output with quiet matches must never say "no match".
2. **Every quiet match is listed** with its path, its current lines, the reference file as the output shows it elsewhere, the kind, who decided, when, until when, and the package, commit or reason. If the decision covers more than one reference file, the output adds: "These lines are in 2 reference files. The decision does not say which one was meant." If a page shortens the list it gives the count, and the JSON file has all of them.
3. **Every decision that does not count is listed** with its outcome. `file-not-checked` may be a count, except for a decision the change touches.
4. **Every decision the change adds, edits or removes is named in full** (§5.4).
5. **A pair of files that the check could not decide stays open,** and so does every match listed in it.
6. **A look is suggested** while any match is open, any pair is undecided, the change touches any decision, a decision is `match-new-in-change`, a signature was removed, the base list could not be read, or the list was refused.
7. **Decisions are shown as the reviewer's words.** Write "noted by reviewer-a", never a bare "reviewed". No output turns a decision into "cleared", "licensed" or "not copied".

The exit code of a completed check does not depend on matches (CHK.3), and it must not depend on decisions.

### 5.2 A change cannot quiet its own matches

In the view of a change, a decision counts only if **all three** hold:

1. **It is in the list on the merge base,** the commit the changed lines are measured from. So the change did not add or edit it.
2. **It is in the list on the tip of the base branch.** So the base branch shows it now. This stops two cases. A decision can sit on a merge base inside a merged branch that added it and took it out again, so that the base branch never showed it. And it can have been withdrawn after this branch began.
3. **On the merge base, the file at that path has this match** (§5.3). So the change did not bring it.

"In the list" means the same entry with every member unchanged. A new end date or corrected line numbers make it a new decision. A list that is missing, not a regular file or not valid on some commit holds no decisions there. A second list elsewhere in that commit does not change what the one at the root holds.

Because of rule 3, a match that a change touches is nearly always open, whatever the list says. The exception is lines that only moved within their file.

**The tip must come from a branch of the target repository, given by name.** A commit does not say which branch it belongs to, and some CI systems hand over the merge base itself. Rule 2 would then compare the merge base with itself.
- The tool reads the tip from the named branch as this clone has it, and works out the merge base from that tip. If it is also given a commit for the changed lines, that commit must be in the history of the tip.
- **If it has only a commit, or the branch is not in the clone, or a tag has the same name, no decision counts** (`base-branch-unknown`). Every match is open, and the output says why and which option names the branch. Changes to the list are still reported.
- The output shows the branch and the commit of its tip. A clone that was not updated has an old tip, and the tool cannot see that.
- The name must come from the person who runs the check or from the hosting site's own variable for the target branch.

### 5.3 The match must be there wherever the decision is

**A decision counts only if, in every commit of the base branch's history whose list holds it, the file has this match.** Otherwise it covers nothing (`match-missing-in-history`).

Without this rule a contributor can plant a decision in one pull request and bring the copy in another. That works with a file that does not exist yet, and also with the code inside a comment, where the second pull request only deletes the comment marks.

**"Has this match" is the check's own result for that commit, not the presence of the lines.** The tool takes the file as that commit has it, and compares it with today's reference, settings and common-code list. The result must be one place in the project file, as defined in §3.1, whose lines have both digests of the decision, in a pair that could be decided. Two reference files with the same lines are two matches at that one place, and that is enough. The line numbers may differ. Code in a comment, a file the check would not read, such as one marked as generated or over the size limit, and lines that stand there twice all fail.

**"The history" is every commit that can be reached from the tip,** through all parents of every merge, not only the first. For a check of the whole project it is the history of `HEAD`. Following first parents is not enough: a contributor can merge the base branch into their own branch and have that fast-forwarded. The commit that planted the decision is then on the second parent's side (case `planted-on-the-other-parent`). For the same reason the tool does not stop where the decision was missing for a while.

**What a tool must do.** For each decision that fits a match now:
1. list the commits that changed the list or the file, through all parents. With `git log` the option `--full-history` is **required**: without it Git leaves out side branches, and with them commits that matter. Both paths are taken from the repository root, and literally. Between the listed commits, both files stay as they were. A merge that takes the list from one side and the file from the other is one of them;
2. leave out those whose list does not hold the decision;
3. for each different version of the file that remains, run extraction and comparison against the reference files of today's match. A version that does not hold the project lines at all fails without that. Versions already seen need no second run.

It reads the bytes Git stores, before any conversion of line endings or other filter. **The tool ignores replace refs and refuses a clone with a grafts file:** both can make Git show another history than the real one. With a grafts file no decision counts (`history-missing`), and the output names the file.

**What it costs:**
- **The full history is needed.** A shallow clone gives `history-missing` and no decision counts, and the output says how to fetch the rest. The same holds for a clone that leaves out old file contents.
- **Time.** Each older version that was listed with the decision is one more comparison. Vendored files have few versions, and a file that is edited often can have many. There is no fixed upper bound. No tool does this yet, and it has not been measured on a real project.
- **A limit.** A tool may stop at a time or size limit. A decision whose history was not checked to the end does not count (`history-not-finished`), its match is open, and the output names the limit.
- **A cache** is safe only if all three hold:
  - its key holds everything that decides the result: the stored bytes of the file version, its path, the digest of the reference file, the extraction and comparison settings, the common-code list, the options that leave files out, and the tool's build;
  - it stores only results of comparisons, never that a decision counts. The list of commits is worked out anew each time, so a rewritten branch is noticed;
  - nothing from a change can write to it.
- **A decision can be lost for good.** If the file was removed, or its match changed, and later came back while the list still held the decision, the decision needs a new `decidedAt`. So it does when a new reference, new settings or another common-code list changes what the check finds in an old version.
- **The branch's own commits count too, unless it is squashed.** With a merge commit, a rebase or a fast-forward they become part of the history. A decision committed before its lines, or one whose match was broken for one commit, then covers nothing. The page of the change cannot know how it will be merged, so it says this next to each added decision. Commit the decision with the lines or after them.

**What follows:**
- If one change brings both the lines and the decision, the decision counts after the merge. The page of that change names the decision. It lists the match too if the change touched its lines. A change that only deletes comment marks does not touch them: its page counts 0 matches, names the decision and suggests a look. With a hidden reference it also says that the file holds the lines, but not whether they match.
- A planted or lost decision can still be accepted: give it a new `decidedAt` in a change. That is a new decision, and the page of that change names it and its match.
- **A file that was deleted together with its decision, and later restored together with it, is quiet again after that merge,** without a new date. The page of the change that restores them names the decision as added. It lists the match too if the change touched its lines. If only the file was deleted and the decision stayed in the list, the match stays open after the restore, until the decision gets a new date.
- A list that was broken in one commit and repaired in a later one starts again with the repair for the commits in between. The page of the repair names every decision as added. Commits before the break still count.
- A decision that is not committed yet counts in a check of the whole project, if it fits.

**One thing this cannot show: what the reference held at that time.** The reference is not in Git, so the tool uses today's. If the project had the lines first, and the same lines were added to the reference later, a decision from before then counts. The page of the change that added it said `no-such-match`, unless the reference was hidden.

### 5.4 A change to the list is never empty

The output of a change names **every** decision the change adds, edits or removes: the whole entry, before any shortening of other lists. This holds when nothing else changed, when the file is not part of the change, and when the list itself was deleted. A look is suggested for each.

For an added or edited one it also shows, **always**, because this needs nothing of the reference:
- whether the file exists;
- whether the file holds the decided lines, and where. This uses the number of lines in `project.lines`;
- a warning when the lines named in `project.lines` do not have the project digest. The digest decides what is covered, so wrong line numbers would mislead the person who approves.

If the reference is not hidden, it also shows what the check finds for the decision (`ifMerged`, with the outcomes from `file-not-checked` to `expired`), and the lines where its match is now. To know this, the tool also compares the files these decisions name. Their matches do not count as matches of the change. Whether the history rule will hold after the merge is not known yet. With a hidden reference this part is left out, because it would answer a guess about the reference, as in §4. The output then says: "Whether these lines match is not shown here."

The output is needed because the diff on a hosting site is not enough: it can fold a long file, and a setting in the repository can fold this one.

If the base list cannot be read, the output says so, and every decision then appears as added. If the new list is refused, the output gives the cause, and does not report the old decisions as removed.

### 5.5 What Git can show, and what is only a convention

**From the commits it is given, a tool can establish:**
- which decisions a change adds, edits or removes;
- whether a decision is on the merge base and on the tip of the base branch;
- what the check finds, with today's reference, in the file on the merge base and on every commit in the history that lists the decision.

**It cannot establish any of this:**

| Case | What happens |
| --- | --- |
| Who approved a change, or that anyone read the page | Only the hosting site knows. Who may merge, and who must approve a change to the list, are settings of the repository, for example a code-owner rule |
| **Direct push** to the base branch | The decision counts from the next check, if its match was there. No page of a change was ever shown |
| **Rewritten history** on the base branch | The tool sees only the new history. One without the commit that planted a decision looks like an honest one |
| **Fork** | The owner of a fork controls its base branch, its list and the way the check is run. Only a run in the target repository, against its base branch, means anything there |
| **Squash merge** | The base branch gets one commit with the net change, which is the simplest case. A branch that goes on after its own squash merge sees its decisions as proposed until it takes in the base branch |
| **Merge commit, rebase or fast-forward** | The branch's own commits become part of the history, so the contributor chooses what they look like. They cannot remove the commits that were there before, and each commit that lists the decision must have the match (§5.3) |
| **Which commit is the tip** | A name given by the change, or an old clone, gives the wrong tip (§5.2) |
| **Who named a private list** | See §2.1.1 |
| **A match that appears because lines were deleted** | The view of a change lists matches that touch added or edited lines. Code that becomes active when its comment marks are deleted is listed only by a check of the whole project, unless a decision names it |
| **Whole-project check** | It has no base, so it cannot tell a merged decision from one just typed. It applies §5.3 and must say: "Decisions were counted without checking that they were merged." A check of a pull request should always be given the base |

So these rules stop a contributor who can only open pull requests. They do not stop someone who can push to the base branch, or a reviewer who merges without reading. The tool must come from a trusted installation, and the configuration of the check, the base branch, a private list and the list of reviewers (§6) from the person who runs it, never from the change.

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

**So the list belongs in a private repository whose readers may know all this, and never in a public one.** For a public project, or one that may become public, use a private list (§2.1). The price is that a pull request does not show its changes, and that only rule 3 of §5.2 protects it: whoever keeps that list must guard it (§2.1.1).

The outputs of a check need the same care. Someone who can open pull requests and read the page can test guesses, which is why §4 and §5.4 hold back answers about an unmerged decision when reference names are hidden. Once a decision is merged, its outcome is an answer.

A salted digest would stop the guess only if the salt were kept out of the list, in one more private file that every checking machine needs. It would still show that the lines match something. This draft does not add it (§10, question 5).

## 10. Decisions for the owner

A "note" here is a decision in the list. Questions 8 and 9 are mostly technical.

1. **May a note hold only while the matched lines on both sides stay exactly the same?** Reformatting the code, or sometimes editing right beside it, brings the match back for a second look. If you later add another file with the same lines to your private code, the note covers that match too. It is listed, but not marked as new. Recommended: yes. Holding on to whole files is stricter, but a match would return after every edit anywhere in either file.
2. **Should a note count only once it is merged, and only if its match was there in every saved version that contains the note?** Merging then means accepting the note. A note merged before its code, or while the code is commented out, never counts. The price: the check needs the full history and takes longer, and a note needs a new date if its code was gone for a while, or if changed settings make an old version look different. Anyone who can merge or push can still quiet a match. It stays listed, but the tool cannot prevent it. This holds for a list kept in the repository. Recommended: yes.
3. **Should each note cover one match in one file, never a whole folder?** A tool can write many notes at once, and a new copy elsewhere is never covered. A large vendored folder can mean hundreds of entries in one change. Recommended: yes.
4. **Should every note end?** After one year for "reviewed" and for own code without a commit, and after three years for vendored code and for own code with a commit. Without an end, a wrong note stays for as long as the lines do. Recommended: yes.
5. **May the list be kept in the project's repository?** Everyone who can read it, now or later in its history, learns which lines match your private code. Where the copy is exact, they have that text. Where it is nearly exact, they can often work out the rest by trying. Recommended: yes for private repositories, no for public ones. A public project keeps a private list outside the repository. Its changes then do not show in a pull request, and most of the protection in question 2 is lost: whoever keeps that list must guard it.
6. **May the list stay unsigned?** A signature is optional. Without one, the name on a note is only text. If you name reviewers, an unsigned list is refused. Recommended: yes.
7. **Is a reviewer's word enough, shown as their word?** For vendored code that is a package name and version. Own code should name the commit it came from; without one, the note ends after one year instead of three. The tool does not check the package or the commit. Recommended: yes. Proof, where you need it, is kept in a separate record.
8. **Are the limits on the written reason right?** One line, only for "reviewed". The tool refuses some words, such as "cleared", "approved" and "licensed", and text that looks like a key. It cannot catch everything, so a person must read each reason. Recommended: yes, agreed unless you object.
9. **Should one bad entry make the whole list unusable?** One typing mistake or merge conflict makes every match show again until it is fixed. Recommended: yes, agreed unless you object.

## 11. Before adoption

The owner's decisions above, a measurement of what the history rule costs on a real repository, and wording for how the tools show open and quiet matches. The project check must meet the rules of §3.1 before it can apply decisions.
