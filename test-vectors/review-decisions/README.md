# Review decision vectors (`traceweave-review-decisions-draft-1`, proposed)

Vectors for the [review decisions draft](../../research/drafts/review-decisions.md). **Status: proposed. Not normative and not adopted.**

Everything here is synthetic. The signing key and the nonce come from public labels; never use them.

| Path | Content |
| --- | --- |
| `example.review-decisions.json` | A valid list with one decision of each kind |
| `quiet.json` | 19 cases in which no decision has a problem to report. In most of them one keeps a match quiet |
| `returned.json` | 19 cases in which a decision does not count, and its match, if there still is one, is open |
| `refused.json` | 55 cases in which the whole list is refused and every match is open |
| `check_review_decisions.py` | The checker |
| `build_fixtures.py` | Rebuilds the four JSON files; `--check` compares only |

A case holds the list as a JSON value. The bytes of its file, which a signature covers, are that value with an indent of 2 and one final line feed. A case that needs broken JSON gives the text instead (`listText`, `baseListText`). `files` at the top holds the synthetic source files that the cases name.

```sh
python3 -I test-vectors/review-decisions/check_review_decisions.py --verbose
python3 -I test-vectors/review-decisions/build_fixtures.py --check
python3 -m unittest tests.test_review_decisions
```

The unit test also switches off each of the checker's own checks in turn, and requires the vectors to notice.

**Not covered:**
- No comparison is run. The matches are written by hand, as a project check would list them, so these vectors do not test that a tool finds the right first and last line.
- The rules for what a page shows (draft §5.1) are covered only as far as counts, the list of matches and the outcome of each decision.
- Key events and time evidence follow the registration record unchanged and have their own vectors.
