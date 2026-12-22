# WEB.6 questions for the owner

Open on 2026-12-22. Nothing below is decided, and preparation can continue without an answer. A baseline run cannot start until these are settled. Background: [protocol](README.md), [readiness audit §7](readiness-audit.md#7-current-state-at-shelf-4dbdcd0).

## 1. When does "no network after loading" begin?

The approved target allows no network requests once everything needed has loaded. Today each job starts a new worker, which requests its script, the loader and the engine again.

- **A. Once per page.** After the first load, later jobs must make no request. This is the plain meaning of the approved target. Shelf must first learn to reuse the engine, also after Cancel ends a worker.
- **B. Once per job.** Each job may load its files first, and only then must it be silent. No Shelf change is needed. The rule needs a strict list of allowed requests, must count "not modified" replies and the loader as well as the engine, and cannot promise that Shelf works offline after loading.

**Recommendation: A.** It keeps the target as approved and matches what a user would expect. A baseline can run before the Shelf change and record the failure as it is. Either way, decide whether the request Shelf makes when a Go reference catalogue is chosen counts as loading.

## 2. Is registration part of WEB.6?

- **A. Leave it out for now.** WEB.6 covers Fingerprint, Compare and Replay. The result must say plainly that registration was not assessed.
- **B. Include it.** This adds 114 observations and at least 4 keyboard tasks. Shelf first needs smaller limits (1 MiB files instead of 16 MiB), a Stop button and a record of which steps completed. Keeping Shelf's larger limits instead would mean changing the reviewed targets.

**Recommendation: A.** The core flows can be ready much sooner, and registration can have its own assessment later.

## 3. Is the "How matching works" page part of WEB.6?

- **A. Leave it out.** Its content was already checked under WEB.4.
- **B. Include it.** This adds the six demonstrations, the two self-checks and their keyboard tasks on each device. If it is included, the limit on long main-thread tasks should cover the page too.

**Recommendation: A** for the first baseline.

## 4. How much testing do suppression catalogues need in Replay?

A suppression catalogue is an optional fifth file that removes common code from a comparison.

- **A. Full set.** Adds 60 cancellation probes, 30 slow-device diagnostics and 40 timed runs.
- **B. Correctness and limits only.** Runs the four prepared cases, without cancellation or timing runs.
- **C. None.** The result must list it as not tested.

**Recommendation: B.** The option is visible to users, so its limits should be tested, but it uses the same worker and Cancel as every other replay.

## 5. Which language profiles must Compare and Replay cover?

This question is new. Fingerprint offers five profiles, but Shelf ships a comparison configuration only for Go. The protocol currently asks for every exposed profile on every path.

- **A. All five everywhere.** 1,200 cancellation probes and 800 timed runs. The other four profiles need configuration files supplied by the tester.
- **B. Five for Fingerprint, Go for Compare and Replay.** 480 cancellation probes and 320 timed runs. The result must name the other four as not tested there, and add each one when Shelf ships its configuration.

**Recommendation: B.** It tests what Shelf offers without extra files. It is narrower than the current rule, so it needs your decision.

## 6. Which devices are available?

The protocol needs a Windows 11 computer (at least 8 GB of memory) with Chrome and NVDA, and an Android 14 or later phone in the 6 GB class with Chrome, TalkBack and an external keyboard.

- **A. You already have both.** Send the models and versions.
- **B. One or both are missing.** That part stays unmeasured, and WEB.6 cannot close until it is measured or the protocol is changed through review. Buying a device needs your separate approval.

**Recommendation:** check what you already have before considering a purchase.

## 7. When may a baseline run start, and on which version?

- **A. Decide later.** Choose the exact Shelf and engine versions once Shelf changes 1–5 in the audit are merged and the exact test files are prepared and reviewed.
- **B. Authorize now on the current version.** Cancellation phases and engine memory could not be measured, and several known keyboard and message problems would be recorded as failures.

**Recommendation: A.**
