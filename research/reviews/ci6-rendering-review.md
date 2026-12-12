# Non-author review: CI.6 rendering allow-list and REG.4 checker (PR #37)

- **Date:** 2026-12-07
- **Target:** PR #37 (`ci6-rendering-allowlist`), reviewed at head `8c340c3de743367ecf9d1bb7ab74fc1c5439d79b` against base `roadmap-v2` (`daffa51`)
- **Gate:** **CI.6** — "The design §2.6 rendering lines join the registration §11 allow-list after a non-author reads every line. The REG.4 rendering checker gives 0 unlisted lines on the CI fixtures, and refuses a rendering without the fixed CI sentence (`notice-missing`)."
- **Verdict:** **CI.6 met** (0 blocking findings; 1 small should-fix applied on the branch; 2 non-blocking notes).

## 1. Line-by-line review of `spec/registration-record.md` §11 vs `research/drafts/ci-signing-design.md` §2.6

Every added rendering template and rule in `spec/registration-record.md` §11 was read line-by-line against `research/drafts/ci-signing-design.md` §2.6:

1. **CI identity line:**
   - Design §2.6: `CI identity: workflow <workflow_ref> in repository <repository> (id <repository_id>), event <event_name>, ref <ref>, commit <sha>, run <run_id> attempt <run_attempt>.`
   - Spec §11: exact byte-for-byte match, filled from verified `claims` (`workflowRef`, `repository`, `repositoryId`, `eventName`, `ref`, `sha`, `runId`, `runAttempt`).
   - Honesty check: names the workflow run and immutable numeric repository id; omits `actor` (avoiding conflation with authorship) and makes no claim about authorship, originality, ownership, or workflow benignity.
2. **Issuer clock (`iat`) line:**
   - Design §2.6: `GitHub says it issued the token naming this signature at <iat>. That is GitHub's clock alone, not independent time evidence.`
   - Spec §11: exact byte-for-byte match, filled from verified `issuerAssertedNotAfter` (`iat`, UTC `YYYY-MM-DDTHH:MM:SSZ`).
   - Honesty check: attributes the timestamp strictly to GitHub's clock and explicitly distinguishes it from independent time evidence (RFC 3161 / OpenTimestamps).
3. **Required fixed CI sentence:**
   - Design §2.6: `A CI identity names a workflow run, not a person who wrote the content; a signing time is not a creation time.`
   - Spec §11: exact byte-for-byte match, required whenever a CI rendering line is shown or `context` is `ci`.
   - Rejection rule: missing fixed CI sentence on a CI rendering is `notice-missing` (`neg-ci-notice-missing`).
4. **Scope check:** No unrelated normative requirement in `spec/registration-record.md` was modified.

## 2. REG.4 checker and fixture audit

Audited `test-vectors/registration/check_registration.py`, `test-vectors/registration/fixtures/rendering-ci.json`, and `test-vectors/registration/negative/neg-ci-notice-missing.json`:

- **Templates (`TEMPLATES["ci-identity"]`, `TEMPLATES["ci-iat"]`):** Both anchor strictly with `^...\Z` (rejecting trailing newlines). Field patterns constrain `workflow_ref` (`[^\s,]+@[^\s,]+`), `repository` (`[A-Za-z0-9._-]+/[A-Za-z0-9._-]+`), `repository_id` / `run_id` / `run_attempt` (`[0-9]+`), `event_name` (`[a-z0-9_]+`), `ref` (`refs/[^\s,]+`), `sha` (40- or 64-hex lowercase), and `iat` (strict UTC `T`), preventing prose injection into template slots.
- **CI.1 positive fixture coverage:** `check_ci_signing_renderings` iterates over every entry of `test-vectors/ci-signing/cases/index.json["positive"]` (all 14 positive cases):
  - commit mode (`commit-push`, `commit-push-filtered`, `commit-push-manifest-only`),
  - release with source (`release-published`),
  - tag without source (`tag-push`),
  - header `typ` / `x5t` variants (`commit-push-header-without-typ`, `commit-push-header-x5t`, `commit-push-header-x5t-not-pinned`),
  - `iat` key-window variants (`commit-push-key-first-seen-late`, `commit-push-key-last-seen-early`),
  - time-evidence variants (`commit-push-time-evidence-in-run`, `commit-push-time-evidence-at-limit`, `commit-push-late-evidence-not-in-bundle`),
  - OR-combined policy (`commit-push-second-entry-matches`).
  None is skipped; all 14 yield 0 unlisted lines (`got []`) and `['notice-missing']` when `CI_SENTENCE` is omitted.
- **Negative fixture and wrong-implementation self-tests:** `neg-ci-notice-missing.json` exercises `notice-missing` under `context: "ci"`. `wrong_implementation_self_test` adds three CI.6 cases: omitting `CI_SENTENCE` with `context: "ci"`, omitting both `context` and `CI_SENTENCE` while keeping CI lines, and inserting an unlisted authorship line (`rendering-unlisted-line` + `authorship-claim`).
- **In-memory sabotage checks:** Confirmed in memory against `check_rendering` that omitting `CI_SENTENCE` triggers `notice-missing` when `context` is `"ci"`, when `context` is omitted with only `ci-iat` present, and when `context` is omitted with only `ci-identity` present; appending a trailing newline to `ci-identity` triggers `rendering-unlisted-line`; and altering a word in `CI_SENTENCE` triggers both `notice-missing` and `rendering-unlisted-line`.

## 3. Verification runs

All checks were run sequentially on the PR branch:

- `test-vectors/registration/check_registration.py --verbose`: exit 0 (`199 positive fixtures, 397 negative fixtures, 14 CI.1 fixture renderings, 55 wrong-implementation cases, 58 codes; all as expected`).
- `tools/validate.py`: exit 0 (`PASS`).
- `tools/validate.py --links-all`: exit 0 (`PASS`).
- `tools/check_hygiene.py --messages origin/roadmap-v2..HEAD`: exit 0 (`PASS`).
- `python -m unittest discover -s tests -v`: exit 0 (`46 tests OK`).
- Privacy scan (`tools/public_history_scrub.py`): exit 0 (`0 hits` across all categories).

## 4. Findings

1. **`should-fix` (resolved on branch) — Stale "pending non-author review under CI.6" qualifiers in `spec/registration-record.md` §11.**
   Lines 739, 740, and 742 of `spec/registration-record.md` carried `, pending non-author review under CI.6`. Updated to `([ci-signing-design.md](../research/drafts/ci-signing-design.md) §2.6, CI.6)` alongside marking CI.6 `met` in `ROADMAP.md`.
2. **`note` — Cross-checking CI rendering values against a paired CI report.**
   `check_rendering` validates `ci-identity` and `ci-iat` template syntax and required fixed sentences, while `check_ci_signing_renderings` renders directly from each CI.1 fixture's `expected` object. Because draft-5 `verification-result.json` intentionally does not carry CI claims (design §2.4 step 7), value-level cross-checking in `check_rendering` is a natural follow-up once CI.3 verifiers produce paired CI verification reports.
3. **`note` — Conditional `CI_SENTENCE` in `check_ci_rendering_lines`.**
   `check_ci_rendering_lines` adds `CI_SENTENCE` to `fixed` when `has_ci_line` is true. `check_ci_signing_renderings` still catches a missing CI line via its `missing_ci == {"notice-missing"}` assertion, so there is no gap; requiring `CI_SENTENCE` unconditionally in `check_ci_rendering_lines` would make the helper self-contained.
