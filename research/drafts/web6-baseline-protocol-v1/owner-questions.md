# WEB.6 questions for the owner

Open on 2026-12-22. Questions 1–5 are still open and can be answered now. Question 6 has an answer, recorded there. Question 7 waits until there is something to authorize. Background: [protocol](README.md), [readiness audit §7](readiness-audit.md#7-current-state-at-shelf-4dbdcd0).

## 1. Network

The target says Shelf makes no network requests once it has loaded. Today every job asks for the engine files again, and choosing a Go reference catalogue asks for a settings file.

- **A.** Keep the rule for the whole page. Shelf must change to pass.
- **B.** Let each job load a fixed list of files first. The rule must also allow the settings request, which happens when the catalogue is chosen, outside any job. No Shelf change, but no promise that it works offline after loading.

**Recommendation: A.**

## 2. Registration

- **A.** Leave it out. The result says it was not assessed.
- **B.** Include it. This adds 114 observations and at least 4 keyboard tasks. Shelf first needs lower size limits, a Stop button and a record of completed steps.

**Recommendation: A.**

## 3. "How matching works" page

- **A.** Leave it out. The result says its accessibility and speed were not assessed. WEB.4 checked its content only.
- **B.** Include it. This adds six examples, two self-checks and keyboard tasks on each device.

**Recommendation: A** for the first run.

## 4. Suppression file in Replay

This optional file tells the comparison to ignore common code. The current rule asks for the full set of tests.

- **A.** Full set: 60 cancel tests, 30 slow-device tests and 40 timed runs.
- **B.** Correct results and size limits only: five cases.
- **C.** None. The result lists it as not tested.

B and C narrow the current rule. **Recommendation: B.**

## 5. Languages in Compare and Replay

Fingerprint offers five. Shelf ships comparison settings for Go only. The current rule asks for all five everywhere.

- **A.** All five: 1,200 cancel tests and 800 timed runs. We must supply settings for the other four.
- **B.** Five in Fingerprint, Go elsewhere: 480 cancel tests and 320 timed runs. The result lists the other four as not tested there.

B narrows the current rule. **Recommendation: B.**

## 6. Devices

Do you have a Windows 11 computer (8 GB or more), and an Android 14 or later phone with about 6 GB and an external keyboard? Please send the models.

Anything missing stays unmeasured, and WEB.6 cannot close without it or a reviewed rule change. Nothing is bought without your approval.

**Answer recorded 2026-12-22.** The owner said that only Parallels, a virtual machine, is available.

- **Desktop:** the protocol's [desktop cell](README.md#2-manifest-and-unresolved-prerequisites) requires a physical Windows 11 x64 computer, so a virtual machine does not fill it. The cell stays unmeasured.
- **Phone:** none was named, so that cell stays unmeasured too.
- **Effect:** WEB.6 cannot close without both devices or a reviewed rule change.

Nothing was bought or authorized. Questions 1–5 are still open.

## 7. Permission to run (later)

This will be asked once Shelf changes 1–6 in the audit, the changes your answers require, the test files and the devices are ready. The request will name exact versions. Approval today could not start a run.
