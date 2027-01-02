# Review decision vectors (`traceweave-review-decisions-draft-1`, proposed)

Vectors for the [review decisions draft](../../research/drafts/review-decisions.md). **Status: proposed. Not normative and not adopted.**

Everything here is synthetic. The signing key and the nonce come from public labels; never use them.

| Path | Content |
| --- | --- |
| `example.review-decisions.json` | A valid list with one decision of each kind |
| `quiet.json` | 40 cases in which no decision has a problem to report. In most of them one keeps a match quiet |
| `returned.json` | 57 cases in which a decision does not count. Its match, if the output lists it, is open |
| `refused.json` | 83 cases in which the whole list is refused and every match is open |
| `check_review_decisions.py` | The checker |
| `build_fixtures.py` | Rebuilds the four JSON files; `--check` compares only |

A case holds the list as a JSON value. The bytes of its file, which a signature covers, are that value with an indent of 2 and one final line feed. A case that needs broken JSON gives the text instead (`listText`, `baseListText`). `files` at the top holds the synthetic source files that the cases name.

- **`pairs`** gives each compared pair of files with its matching regions. The checker joins the regions, splits identical files, and narrows to the changed lines, in the order of draft §3.1.
- **`change`** makes a case the view of a change: the changed lines, and the merge base with its list and files.
- **`history`** gives the commits that changed the list or the file, through all parents, the tip first. `complete` is false for a shallow clone, `graftsFile` is true for one with a grafts file, and `finished` is false if the tool reached a limit. In the view of a change, a case without `history` was not given a base branch.
- **A file in a commit** comes with `regions`: what the check finds in that version against today's reference file. Code in a comment has none.
- **`privateList`** marks the list as one named by the person who runs the check.

| Subject | Cases |
| --- | --- |
| Decisions planted before their code (§5.2, §5.3) | `planted-before-the-file`, `planted-before-the-lines`, `planted-then-merged`, `planted-then-merged-in-change`, `added-with-the-lines`, `re-added-to-accept-it` |
| Lines that were there but inactive (§5.3) | `commented-out-when-added`, `comment-marks-removed-in-change`, `comment-marks-removed-with-the-decision`, `comment-marks-removed-with-a-new-date`, `hidden-comment-marks-removed-with-the-decision`, `marked-generated-when-added`, `undecided-when-added`, `twice-in-the-file-when-added`, `decision-on-inactive-lines`, `hidden-decision-on-inactive-lines` |
| Merges that bring a branch's own commits, and gaps (§5.3) | `entry-removed-and-put-back`, `lines-removed-and-put-back`, `planted-on-the-other-parent`, `list-broken-then-repaired`, `file-removed-and-restored`, `both-removed-and-restored` |
| History that is not whole or not checked to the end (§5.3) | `history-cut-off`, `history-cut-off-after-a-gap`, `history-with-a-grafts-file`, `history-not-finished`, `history-not-finished-in-change` |
| A change to the list only (§5.4) | `decision-only-change`, `decision-without-a-file`, `edited-in-change`, `end-date-moved-in-change`, `removed-in-change`, `list-deleted-in-change`, `lines-member-disagrees`, `guess-with-reference-hidden`, `hidden-decision-without-a-file` |
| Identical files (§3.1) | `identical-copies`, `identical-copy-sorts-later`, `identical-copy-in-change` |
| Merge base and base branch (§5.2) | `never-on-base-branch`, `withdrawn-on-base-branch`, `base-given-as-a-commit`, `base-list-unreadable` |
| Where the list is (§2.1) | `second-list`, `second-list-other-case`, `list-in-a-folder`, `list-is-a-link` |
| The private list (§2.1.1) | `private-list`, `private-list-in-change`, `private-list-file-new-in-change`, `private-and-repository-list`, `private-list-in-the-checkout`, `private-list-hides-deletion`, `private-list-base-branch-has-list` |
| Several reference files (§3.2, §5.1) | `same-reference-lines-in-two-files`, `identical-reference-files` |
| First and last line (§3.1) | `same-lines-in-both-views`, `regions-joined`, `regions-joined-in-another-order`, `regions-apart` |

```sh
python3 -I test-vectors/review-decisions/check_review_decisions.py --verbose
python3 -I test-vectors/review-decisions/build_fixtures.py --check
python3 -m unittest tests.test_review_decisions
```

The unit test also switches off each of the checker's own checks in turn, and requires the vectors to notice.

**Not covered:**
- No comparison is run. The regions are written by hand, so these vectors do not test that a tool finds the right ones.
- No Git is run. The commits are given as data, so these vectors do not test that a tool finds the right branch, merge base or history.
- The rules for what a page shows (draft §5.1) are covered only as far as counts, the list of matches, the changed decisions and the outcome of each decision.
- Key events and time evidence follow the registration record unchanged and have their own vectors.
