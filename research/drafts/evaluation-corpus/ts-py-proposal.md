# TypeScript and Python M3 corpus: candidate manifest

Status: **candidates only, proposed, not acquired, 2026-12-06.** Nothing listed here has been cloned, downloaded or extracted, and acquisition is **not** approved: the 2026-11-23 approval ([protocol §14.2](../evaluation-protocol.md#142-acquisition-approval-m31)) covers the 48 Go and Rust repositories only. This draft changes nothing normative and closes no gate. It prepares roadmap gates TS.4 and PY.4 ("Own M3 split, reported separately and not pooled", [ROADMAP.md](../../../ROADMAP.md)).

| File | Contents |
| --- | --- |
| `manifest-proposal-ts-py.json` | The pool snapshots (100 GitHub search results per language, retrieved 2026-12-06), the selection walk with every verdict and its facts, and 48 proposed entries (24 TypeScript, 24 Python) with pinned revision, licence files and digests, licence expression, redistribution status, sizes, split group, provisional split and rationale |
| `verify_manifest_ts_py.py` | Adapter around the unchanged `verify_manifest.py`: same schema subset and semantic checks, with the language-specific values replaced (listed in its docstring), the path-rule text pinned, a query/bounds check, and a `--self-test` |

## Result

```
$ python3 -I research/drafts/evaluation-corpus/verify_manifest.py research/drafts/evaluation-corpus/manifest-proposal-ts-py.json
INVALID E-SCHEMA: $.manifestVersion: must equal 'traceweave-m3-corpus-manifest-draft-3'          (exit 1)
$ python3 -I research/drafts/evaluation-corpus/verify_manifest_ts_py.py
VALID: 48 entries; split digest d2d1481012969a565d3020d3dcd4a0be2238c0fbf4b1f4da72cbfe8be4e18a9a; 132 held-out negative searches; 21 labelled same-domain   (exit 0)
$ python3 -I research/drafts/evaluation-corpus/verify_manifest_ts_py.py --self-test
self-test: manifest valid; 22 broken copies rejected with the expected code; 0 failures   (exit 0)
```

The unchanged checker rejects the file at its first schema constant: its schema and its walk, split and totals loops fix the languages to Go and Rust. The adapter reruns every check of `verify_manifest.py` on the TypeScript and Python keys. Its `--self-test` builds 22 broken copies on the TypeScript and Python keys, one rule broken in each (exclusions, pinned path rules, query and bounds, schema keys, dependency edge, walk, split, licence, group, pool, totals, status), and requires each to be rejected with its expected code. The `--self-test` of `verify_manifest.py` builds Go/Rust mutations and is not run on this file. The Go/Rust manifest still passes the unchanged checker (exit 0, digest `146acfc2…69dce3`).

## Measured

- **Pools.** `language:TypeScript` and `language:Python` with the §3.1 bounds; GitHub reported 1,220 and 1,616 matching repositories, and the first 100 of each by stars are committed.
- **Walks.** TypeScript reached 24 acceptances at visit 35, Python at visit 43. Rejections, TypeScript: `licence-not-allowed` 5 (GPL-2.0, AGPL-3.0 ×3, and CC with MIT), `licence-unclassified` 3, `too-few-eligible-files` 3. Python: `licence-not-allowed` 6, `licence-unclassified` 5, `owner-already-selected` 3 (all `openai`), `licence-file-missing` 2, `list-repository` 2, `too-few-eligible-files` 1. No revision was unresolved and no tree was truncated.
- **Licences of the entries** (classifier `m3-licence-classifier-v1`, unchanged): TypeScript MIT 22, Apache-2.0 2; Python MIT 15, Apache-2.0 5, BSD-3-Clause 4. All are `permitted-with-notice`; the project redistributes none.
- **Size.** GitHub size including history: 544,146 KiB TypeScript, 395,638 KiB Python, 939,784 KiB (about 918 MiB) in all, an upper bound on a depth-1 fetch. Eligible paths from the pinned tree listings, before content rules: TypeScript 3,873 paths, 18,159,457 bytes; Python 4,808 paths, 34,981,926 bytes. No oversize path. 22 symbolic links and 3 submodules in the whole trees of the entries, counted as for Go/Rust (`symlinkCount` and `submoduleCount` count every such tree entry, not only those on eligible paths); 2 of the 22 links are on eligible paths (`9001/copyparty`), and they are excluded.
- **Split** (provisional and **expected to change** at acquisition, see item 5 below; §4.2 rule and salt unchanged): 12 + 12 groups per language, 66 unordered held-out searches per language, 132 in all, as for Go/Rust.
  - TypeScript held-out: realworld-apps/realworld, vadimdemedes/ink, solidjs/solid, vuejs/vitepress, tailwindlabs/headlessui, fullcalendar/fullcalendar, bvaughn/react-virtualized, oldj/SwitchHosts, radix-ui/primitives, Molunerfinn/PicGo, vueuse/vueuse, fastapi/full-stack-fastapi-template.
  - Python held-out: deezer/spleeter, huggingface/peft, openai/whisper, MetaCubeX/mihomo, Dao-AILab/flash-attention, psf/requests, swisskyrepo/PayloadsAllTheThings, pallets/flask, joke2k/faker, jhao104/proxy_pool, chubin/cheat.sh, ungoogled-software/ungoogled-chromium.
- **Empty Python files.** 258 of the 4,808 eligible Python paths are 0 bytes (mostly `__init__.py`; 217 of them in TheAlgorithms/Python). On the held-out split it is 18 of 1,429 (1.3%), largest share 2 of 22 in one repository (9.1%). Each would be an `under-16-tokens` exclusion, which counts against the §3.4 bound (5% per language, 25% per repository). Non-empty files under 16 tokens cannot be counted before acquisition. TypeScript has no 0-byte eligible path.

## How it was produced

One lookup on 2026-12-06, read-only GETs through `gh api` (authenticated): two search requests, then per visited repository the default-branch head (`repos/{repo}/branches/{branch}`), the recursive tree at that commit, and each root licence file's blob (`git/blobs/{sha}`), held in memory to compute SHA-256 and length and to classify it. No repository was cloned and no file other than a licence file was read. The script is not kept, as for Go/Rust; the manifest records what it produced and the adapter rechecks everything that follows from that record.

## Where it differs from Go/Rust, and why

1. **Dates.** Snapshot 2026-12-06, so the query is `created:<2023-12-06 pushed:>=2025-12-06` (§3.1 sets creation at least three years before the snapshot; the one-year push bound is kept relative in the same way). Revision resolution used the REST branch endpoint instead of `git ls-remote`, which this lane was not cleared to run; both return the branch head commit. Licence bytes came from the git blob API, not `raw.githubusercontent.com`; the blob SHA-1 is the same object. Licence URLs keep the raw form the schema requires, for the acquisition recheck.
2. **Development-exposed owners `microsoft` and `python` added**, by the §3.5 reasoning: the `ts-tokens` cross-check lexed TypeScript 6.0.3's own `lib/*.js` and `lib/*.d.ts` ([profiles/typescript.md §11](../../../profiles/typescript.md)), and the `py-tokens` cross-check lexed the CPython 3.14.6 standard library, 1,852 files ([profiles/python.md §11](../../../profiles/python.md)). No current entry depends on this: neither walk reached a `microsoft` or `python` repository (`microsoft/qlib` is in the Python pool beyond the walk). The Go/Rust census and development-exposed owners stay listed.
3. **Eligible paths** (recorded in `selection.eligiblePathRules`; §3.4 defines Go and Rust only):
   - **TypeScript:** `.ts`, `.mts`, `.cts` only. `.tsx`/`.jsx` are left out because `tsx-tokens` is deferred and not frozen (TSOD-1); `.js`/`.mjs`/`.cjs` are left out of a TypeScript split because JSX in `.js` must be deferred rather than counted as a lexical error (profile §2) and because `.js` in TypeScript repositories is often build output. Declaration files are excluded (TSOD-7). Test files `*.test.ts`/`*.spec.ts`, and the directories `__tests__`, `__mocks__`, `fixtures`, `dist`, `build`, are excluded alongside the Go list.
   - **Python:** `.py`, `.pyw` (`.pyi` stubs are excluded by profile selection). `test_*.py`, `*_test.py`, `conftest.py`, `setup.py` (as Rust's `build.rs`), `*_pb2.py` and `*_pb2_grpc.py` (as Go's `.pb.go`), and the directories `vendored`, `_vendor`, `site-packages`, `__pycache__`, `venv`, `build`, `dist` are excluded alongside the Go list. Directories starting with `_` are kept, unlike Go, because `_`-prefixed Python packages are ordinary source.
4. **Content rules, at acquisition (proposed).** TypeScript: the profile's TSOD-7 rules, `@generated` or `DO NOT EDIT` in the first 2,048 bytes, a `.min.*` name or a line over 4,096 bytes. Python: `@generated` in the first 1,024 bytes, or a line there matching `(?i)^\s*#.*\b(auto-?generated|generated by|do not edit)\b` (the Rust rule with `#` comments). Then lexing and the 16-token rule as §3.4.
5. **Dependency links, at acquisition (proposed).** As for Go/Rust (§3.6 step 3), declarations are read only from manifest files **outside excluded directories**: a file counts when no directory component of its path is excluded by that language's path rule (item 3), so a `package.json` under `test/`, `fixtures/` or `examples/`, or a `requirements.txt` under `examples/`, is not read. Symmetric, as §4.1.
   - **TypeScript.** *X* is linked to *Y* when a key of `dependencies`, `devDependencies`, `peerDependencies` or `optionalDependencies` in a counted `package.json` of *X* (for an `npm:` alias, the aliased package name) equals the `name` of a counted `package.json` of *Y*.
   - **Python.** Names of *Y*: `[project] name` and `[tool.poetry] name` in `pyproject.toml`, and `[metadata] name` in `setup.cfg`. Requirements of *X*: `pyproject.toml` `[project] dependencies`, `[project.optional-dependencies]`, `[dependency-groups]`, `[tool.poetry.dependencies]`, `[tool.poetry.dev-dependencies]` and `[tool.poetry.group.*.dependencies]`; `setup.cfg` `[options] install_requires`, `setup_requires`, `tests_require` and `[options.extras_require]`; every `requirements*.txt`, with `-r`/`-c` includes followed only to counted files. Names are compared after PEP 503 normalization, ignoring version specifiers, extras and markers. `setup.py` is not read (it would have to be run or parsed), so a name declared only there links nothing; this is open.
   - **Likely replacements**, from public dependency information gathered by the review (dependency-graph SBOMs and path-only code search on the default branch, which equals every pinned commit); each is to be confirmed from the pinned files at acquisition:

     | Later repository (rejected) | Earlier accepted repository | Declaration |
     | --- | --- | --- |
     | `alan2207/bulletproof-react` (TS walk 18, tuning) | `mswjs/msw` (4) | `msw` in `apps/react-vite/package.json` and two other `apps/*/package.json` |
     | `conventional-changelog/commitlint` (TS 22, tuning) | `mswjs/msw` (4) | `@commitlint/cli` in `msw`'s root `package.json` |
     | `vueuse/vueuse` (TS 29, held-out) | `vuejs/vitepress` (10) | `@vueuse/core` in `vitepress`'s root `package.json` |
     | `fastapi/full-stack-fastapi-template` (TS 30, held-out) | `radix-ui/primitives` (21) | `@radix-ui/*` in `frontend/package.json` |
     | `psf/requests` (Py 18, held-out) | `cookiecutter/cookiecutter` (14) | `requests` (the SBOMs also list it for `deezer/spleeter` and `huggingface/peft`, possibly transitively) |
     | `pallets/flask` (Py 33, held-out) | `locustio/locust` (31) | `flask` |

     That is at least 4 TypeScript and 2 Python replacements, within the limit of 8 per language. Two TypeScript held-out, two TypeScript tuning and two Python held-out groups change, so the **provisional split and its digest are expected to change**; the replacements' own links (walk positions 36 onward in TypeScript, 44 onward in Python) are unchecked.
   - **`huggingface/peft` and `Dao-AILab/flash-attention`.** `peft` names `flash-attn` only in `examples/sft/requirements.txt` and `examples/sft/requirements_colab.txt` (review F3). Under the directory scope above those files are not read, so `flash-attention` (walk 17, held-out) is expected to stay. Reading `examples/` would reject it as well.
6. **Checker.** A new adapter rather than edits to `verify_manifest.py` or `manifest.schema.json`, so the approved Go/Rust files are byte-identical.

## What remains open

- **Protocol text.** `m3-eval-draft-10` is a Go and Rust protocol (title, §3.1 query, §3.4, §4.1, §14). Items 2–5 above are proposals in this file, not protocol rules; they need a protocol revision or a separate TS/Py protocol, reviewed, before acquisition. Whether TS and Python reuse the frozen Go/Rust grid, budget and verdict rule or tune their own is not decided here.
- **Acquisition approval.** Needs the owner. Until then, eligibility after the content rules, generated and minified files, lexing errors, token counts, dependency links and duplicate content cannot be checked, so entries and split can still change by mechanical replacement.
- **Empty and very short Python files** count against the §3.4 exclusion bound. The held-out split is under it on 0-byte files alone (1.3%), but short non-empty `__init__.py` files are unmeasured. Excluding 0-byte files as a path rule (the tree listing gives sizes) is one option.
- **`.js`, `.mjs`, `.cjs` in the TypeScript split (owner decision).** The draft leaves them out (item 3). Reviewer's view (F4): the frozen stage-1 profile takes them (TSOD-1); the profile's JSX-in-`.js` rule is a recording rule, not a reason to drop every `.js` file, and build output is already covered by the `dist`/`build` and minified-file rules. Leaving `.js` out is acceptable if TS.4 states that it gives no evidence for the `.js` half of stage-1 `ts-tokens`; otherwise include them with the profile's deferral recording.
- **Protocol version field (owner decision).** The manifest and adapter name `m3-eval-draft-10`, which does not contain the TypeScript/Python rules. Reviewer's view (F1): a protocol revision or TS/Python annex with its own version string should carry items 2–5, reviewed by a non-author, and the manifest should then name that version; the field is left unchanged until that decision.
- **What the mechanical rule admits.** As for Go/Rust, popularity decides the pool and the hash decides the order, so the entries include tutorials and collections: `swisskyrepo/PayloadsAllTheThings` (10 eligible paths, at the minimum), `wistbean/learn_python3_spider`, `TheAlgorithms/Python` and `keon/algorithms` (both algorithm collections, both tuning), and `MetaCubeX/mihomo` (a game-API client). `MetaCubeX/mihomo` also passes the one-year push bound only through other branches: its pinned default-branch head (`main`) is dated 2025-02-21, before `pushed:>=2025-12-06`, while the repository-wide push time is 2026-12-05 (checked by `gh api`, review F7). It is the only entry whose pinned head predates the bound. A rule on the pinned head's commit date would remove it; that is a protocol change, the same property exists in the Go/Rust walk, and it is flagged here, not resolved. TypeScript repositories whose code is mostly `.tsx` enter with few `.ts` files (`realworld-apps/realworld` 11, `ionic-team/ionicons` 11, `react-bootstrap/react-bootstrap` 28). Keeping the rule mechanical is this draft's position.
- **The snapshot is not refreshable.** Rerunning the queries later gives different pools; the committed snapshot is what a reviewer reproduces.

## Re-check under selection rules version 2 (protocol draft 5)

Added 2026-12-07. On the owner's direction of that date, [protocol draft 5](../evaluation-protocol-ts-py.md) widens the TypeScript split to `.js`, `.mjs`, `.cjs`, `.tsx` and `.jsx` (selection rules version 2, protocol §3.2–§3.4, §4.3). The manifest and adapter in this directory are **not changed**: they record the version-1 walk, and still pass (`VALID`, split digest `d2d14810…4e18a9a`). This section checks the 24 TypeScript entries against version 2 using only what is committed here.

**Per-extension counts are not in the committed records.** Each walk position records `eligiblePathCount` and `eligiblePathBytes` for version-1 paths (`.ts`, `.mts`, `.cts`) only; no tree listing and no count per extension was kept ("How it was produced"). So the version-2 eligible path counts per extension cannot be computed from this directory. They need the pinned tree listings again (read-only `git/trees` requests at the recorded revisions, the same requests that produced the manifest), and the walk and manifest are regenerated from them before acquisition (protocol §4.3, §14). The Python walk is unaffected.

**What the committed records do settle:**

| Walk | Repository | Version 1 | Under version 2 |
| --- | --- | --- | --- |
| 2 | `postcss/postcss` | rejected, `too-few-eligible-files` (1 path) | accepted if it has ≥ 10 eligible paths of the eight extensions (its source is JavaScript); likely |
| 15 | `typescript-cheatsheets/react` | rejected, `too-few-eligible-files` (1 path) | accepted if ≥ 10 paths; unknown |
| 24 | `catppuccin/catppuccin` | rejected, `too-few-eligible-files` (7 paths) | accepted if ≥ 10 paths; unknown |
| 35 | `react-bootstrap/react-bootstrap` (tuning) | accepted, 24th | leaves the walk if one of the three above is accepted |
| 34 | `typeorm/typeorm` (tuning) | accepted, 23rd | leaves if two are accepted |
| 32 | `adonisjs/core` (tuning) | accepted, 22nd | leaves if all three are accepted |

Licence and owner verdicts do not depend on paths and do not change. No entry is near the 20 MiB eligible-bytes limit under version 1 (largest `typeorm/typeorm`, 4,613,548 bytes); the limit is rechecked because JavaScript adds bytes. Every version-1 entry keeps at least its version-1 paths except those removed by the two new path rules (`.min.*` names do not apply to `.ts` files; `compiled-sibling` removes only JavaScript paths), so **no entry can fall below 10 eligible paths** under version 2.

**Replacements to expect, by dependency (unchecked).** If `postcss/postcss` is accepted at walk 2, it is the earlier side of every link to it (protocol §4.1). `postcss` is a common direct `devDependency` of Tailwind-based packages, so `vuejs/vitepress` (10, held-out), `tailwindlabs/headlessui` (11, held-out) and `alan2207/bulletproof-react` (18, tuning, already expected to be replaced) are candidates for replacement, read from the projects' nature and **not checked** against their pinned `package.json` files. With the version-1 list (`alan2207/bulletproof-react`, `conventional-changelog/commitlint`, `vueuse/vueuse`, `fastapi/full-stack-fastapi-template`), TypeScript could approach or exceed the limit of 8 replacements; a ninth stops TypeScript acquisition (M3 §4.3).

**Coverage for `.tsx`/`.jsx` (protocol §3.4).** The floor for a per-profile `tsx-tokens` claim is at least 6 of the 12 held-out groups with at least 10 `tsx-tokens` files each, those files at least 20% of the held-out TypeScript files, and the same 6-of-12 condition on the tuning split. From the projects' nature only (unverified), the entries expected to carry `.tsx`, `.jsx` or JSX in `.js`:
- held-out (provisional): `realworld-apps/realworld`, `vadimdemedes/ink`, `tailwindlabs/headlessui`, `fullcalendar/fullcalendar`, `bvaughn/react-virtualized` (JSX in `.js`), `oldj/SwitchHosts`, `radix-ui/primitives`, `fastapi/full-stack-fastapi-template` (expected to be replaced); `solidjs/solid` possibly;
- tuning: `ionic-team/ionicons`, `alan2207/bulletproof-react` (expected to be replaced), `JedWatson/react-select`, `airbnb/visx`, `react-bootstrap/react-bootstrap` (leaves the walk if any rejected repository above is accepted).

So the held-out floor looks reachable (about 7 plausible groups) but with little margin once replacements are made, and the tuning floor depends on which tail entries survive. Both are known only after the walk recomputation (per-extension path counts) and, for JSX in `.js`, after acquisition. Selection is not changed to meet a floor; a profile below it is reported without a per-profile claim.

## Recount under selection rules version 2, from the pinned tree listings

Added 2026-12-07 by the non-author [review of draft 5](../../reviews/tspy-draft5-review.md). The 35 visited TypeScript walk positions were recounted from read-only recursive `git/trees` listings at their pinned revisions (no listing truncated; no file content read). Data: [ts-v2-path-counts.json](ts-v2-path-counts.json); checker: [verify_ts_v2_recount.py](verify_ts_v2_recount.py) (`python3 -I verify_ts_v2_recount.py`, and `--self-test`). The version-1 counts reproduce the manifest's `eligiblePathCount`, `eligiblePathBytes` and `oversizePathCount` at all 35 positions, so the counting matches the committed walk. Profiles are counted by extension, as the TypeScript profile's TSOD-14 routes files (`ts-tokens`: `.ts`, `.mts`, `.cts`; `tsx-tokens`: `.tsx`, `.jsx`, `.js`, `.mjs`, `.cjs`); these are path counts, before the content rules of protocol §3.3.

**The walk under §3.2 version 2 as written.** It replaces the expectations of the previous section:

| Walk | Repository | Version 1 | Version 2 | Verdict |
| --- | --- | --- | --- | --- |
| 2 | `postcss/postcss` | 1 | 8 (`.js` 6, `.mjs` 1, `.ts` 1); `compiled-sibling` removes 23 `lib/*.js` files that sit beside hand-written `lib/*.d.ts` | still rejected, `too-few-eligible-files` |
| 15 | `typescript-cheatsheets/react` | 1 | 4 | still rejected |
| 24 | `catppuccin/catppuccin` | 7 | 10, exactly the minimum | **accepted**, tuning |
| 35 | `react-bootstrap/react-bootstrap` | 28 | 185 | leaves the walk (25th acceptance) |

Accepted (24, before dependency links): walk 1, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 34: the version-1 list with `catppuccin/catppuccin` in place of `react-bootstrap/react-bootstrap`. No entry is near the 20 MiB byte limit (largest accepted `solidjs/solid`, 5,270,918 bytes; `typeorm/typeorm` 4,658,323). No path was removed as `minified-name` except 9 in `socketio/socket.io`; every `compiled-sibling` removal (28 paths in five repositories, 23 of them in `postcss/postcss`) came from a declaration sibling (`s.d.ts`), none from a source sibling (`s.ts`, `s.tsx`).

**Replacements.** The four known dependency replacements are all still in the list: `alan2207/bulletproof-react` (18), `conventional-changelog/commitlint` (22), `vueuse/vueuse` (29), `fastapi/full-stack-fastapi-template` (30). Because `postcss/postcss` stays rejected, the `postcss` cascade the previous section feared does not arise under the rule as written. The first replacement is walk 35, `react-bootstrap/react-bootstrap` (pinned, 185 paths, MIT); the next three come from walk 36 onward, which has no pinned facts (36 `justjavac/wechat-miniapp-radar`, GPL-3.0 by GitHub's detection, so expected `licence-not-allowed`; then 37 `xyflow/xyflow`, 38 `pmndrs/zustand`, 39 `tusen-ai/naive-ui`). On known facts TypeScript needs 4 replacements, not more than 8; links of `catppuccin/catppuccin` and of the replacements need their pinned `package.json` files, which this recount did not read. `catppuccin/catppuccin` sits at exactly 10 paths, so one file lost to the content rules at acquisition rejects it (A25) and costs a fifth replacement.

**Coverage floor (protocol §3.4), path level, `tsx-tokens` by extension:**

| Split | Groups with ≥ 10 `tsx-tokens` paths | `tsx-tokens` share of paths | Floor (6 of 12, 20%) |
| --- | --- | --- | --- |
| Held-out, before replacements | 9 of 12 | 844 of 2,849 (29.6%) | met |
| Tuning, before replacements | 7 of 12 | 967 of 2,814 (34.4%) | met |
| Held-out, after the 4 known replacements and walk 35 (10 known groups) | 8 of 10 | 772 of 2,345 (32.9%) | met whatever the 3 further acceptances hold; worst case 7 of 12 |
| Tuning, the same (11 known groups) | 6 of 11 | 870 of 2,477 (35.1%) | met only if the further groups do not move `typeorm/typeorm` into held-out; worst case 5 of 12 |

With the likely next acceptances (37, 38, 39) placed by the split key, held-out has 9 of its 11 known groups at ≥ 10, so the held-out floor holds whatever those three contain; tuning has 5 known groups at ≥ 10 (`airbnb/visx`, `JedWatson/react-select`, `socketio/socket.io`, `rrweb-io/rrweb`, `react-bootstrap/react-bootstrap`) and needs one of `pmndrs/zustand` or `tusen-ai/naive-ui` to reach 6. Counting only `.tsx` and `.jsx` (no `.js`), held-out before replacements still has 8 groups at ≥ 10. So the held-out floor is reachable with margin; the tuning floor is reachable but rests on the unpinned replacements. Content rules and `tsx-tokens` lexical errors (TSOD-8) can lower every figure.

## Review dispositions

Independent [review](../../reviews/tspy-corpus-proposal-review.md) of `b02bbae`, at `8b9e674`. It reproduced both pools and all 72 fact-bearing walk positions (pinned heads, trees, licence files and path counts) and found the frozen files byte-identical.

| Finding | Disposition |
| --- | --- |
| F1 (blocking): language rules are in no frozen protocol, yet `protocolVersion` names `m3-eval-draft-10` | Owner decision; field unchanged, reviewer's view added under "What remains open" |
| F2: likely replacements understated | Fixed: six listed in item 5 (4 TypeScript, 2 Python); split marked as expected to change |
| F3: dependency files have no directory scope | Fixed: "outside excluded directories", as Go/Rust, with the tables and file forms enumerated; applied to `peft`/`flash-attention` (item 5) |
| F4: leaving out `.js`/`.mjs`/`.cjs` narrows TS.4 | Owner decision; reviewer's view added under "What remains open" |
| F5: `symlinkCount` convention ambiguous | Fixed: whole-tree count stated, 2 of 22 on eligible paths (Measured) |
| F6: adapter has no self-test; path rules not pinned | Fixed: `--self-test` with 22 TypeScript/Python mutations; `eligiblePathRules` pinned by `const` to the text in the adapter; new `E-QUERY` check ties the query strings to `queryBounds` and the bounds to `snapshotDate` |
| F7: `MetaCubeX/mihomo` pinned head predates the push bound | Flagged under "What the mechanical rule admits"; not resolved, since a rule change is a protocol decision |
| F8: method differences equivalent; same-domain label informational | No change |
