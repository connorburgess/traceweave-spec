# TypeScript and Python M3 corpus: candidate manifest

Status: **candidates only, proposed, not acquired, 2026-12-06; manifest regenerated under selection rules version 2 on 2026-12-11** ([below](#regenerated-manifest-under-selection-rules-version-2-2026-12-11)), **and re-pinned to selection rules version 3 the same day** ([below](#selection-rules-version-3-2026-12-11)). **Acquired on 2026-12-11** under the owner's D6 approval of that day (selection rules version 2), in the implementation repository: the acquisition record is `eval/tspy/acquisition.json` and the acquired manifest `eval/tspy/manifest.json`. At acquisition, Python `psf/requests` and `pallets/flask` were rejected as `dependency-linked` and replaced under §4.3 by `soimort/you-get` and `tornadoweb/tornado`. This file and `manifest-proposal-ts-py.json` remain the proposal: the manifest's `status` stays `proposed, not acquired`, because it records the walk as proposed, and `verify_manifest.py` admits acquisition-time rejections (the two Python links) only in a manifest whose status is `acquired` (`E-STATUS`). The 2026-11-23 approval ([protocol §14.2](../evaluation-protocol.md#142-acquisition-approval-m31)) covers the 48 Go and Rust repositories only. This draft changes nothing normative and closes no gate. It prepares roadmap gates TS.4 and PY.4 ("Own M3 split, reported separately and not pooled", [ROADMAP.md](../../../ROADMAP.md)).

| File | Contents |
| --- | --- |
| `manifest-proposal-ts-py.json` | The pool snapshots (100 GitHub search results per language, retrieved 2026-12-06), the selection walk with every verdict and its facts, and 48 proposed entries (24 TypeScript, 24 Python) with pinned revision, licence files and digests, licence expression, redistribution status, sizes, split group, provisional split and rationale. Since 2026-12-11 it is the manifest regenerated under selection rules version 2 (protocol `m3-eval-tspy-draft-5`), re-pinned the same day to selection rules version 3 (protocol `m3-eval-tspy-draft-6`) with the walk unchanged; the version-1 manifest is in git history (`roadmap-v2` at `960fdb0`) |
| `verify_manifest_ts_py.py` | Adapter around the unchanged `verify_manifest.py`: same schema subset and semantic checks, with the language-specific values replaced (listed in its docstring), the path-rule text pinned, a query/bounds check, the selection-rules digest recomputed from the protocol, the path-rule counts and the TypeScript dependency links cross-checked against the committed recounts, and a `--self-test` |
| `ts-v2-path-counts.json`, `ts-v2-dependency-facts.json`, `ts-v2-walk-36-55.json`, `verify_ts_v2_recount.py` | The version-2 recount of the TypeScript walk from the draft-5 review (2026-12-07), with provisional facts for walk 36 to 55 |
| `ts-v2-walk-36-40.json` | Pinned facts for TypeScript walk 36 to 40 (2026-12-11): revision, licence files classified by `m3-licence-classifier-v1`, version-2 path counts, `package.json` facts |
| `py-v2-path-counts.json` | Python path counts at the pinned revisions with and without the 0-byte rule, per repository (decision D4) |

## Result

```
$ python3 -I research/drafts/evaluation-corpus/verify_manifest.py research/drafts/evaluation-corpus/manifest-proposal-ts-py.json
INVALID E-SCHEMA: $.manifestVersion: must equal 'traceweave-m3-corpus-manifest-draft-3'          (exit 1)
$ python3 -I research/drafts/evaluation-corpus/verify_manifest_ts_py.py
VALID: 48 entries; split digest edbabcc6d12a37c4a850c78bd0395859d302f9c664818686d3b8f72ed8f75e57; 132 held-out negative searches; 19 labelled same-domain; 5 TypeScript dependency-linked rejections recomputed from the pinned package.json files   (exit 0)
$ python3 -I research/drafts/evaluation-corpus/verify_manifest_ts_py.py --self-test
self-test: manifest valid; 56 broken copies rejected with the expected code; 0 failures   (exit 0)
```

These are the outputs for the regenerated manifest (2026-12-11). The version-1 manifest gave `VALID: 48 entries; split digest d2d1481012969a565d3020d3dcd4a0be2238c0fbf4b1f4da72cbfe8be4e18a9a; 132 held-out negative searches; 21 labelled same-domain` and a self-test of 25 broken copies (22 when first committed). The rest of this section, and "Measured" below, describe the version-1 manifest of 2026-12-06.

The unchanged checker rejects the file at its first schema constant: its schema and its walk, split and totals loops fix the languages to Go and Rust. The adapter reruns every check of `verify_manifest.py` on the TypeScript and Python keys. Its `--self-test` builds 22 broken copies on the TypeScript and Python keys, one rule broken in each (exclusions, pinned path rules, query and bounds, schema keys, dependency edge, walk, split, licence, group, pool, totals, status), and requires each to be rejected with its expected code. The `--self-test` of `verify_manifest.py` builds Go/Rust mutations and is not run on this file. The Go/Rust manifest still passes the unchanged checker (exit 0, digest `146acfc2…69dce3`).

## Measured

- **Pools.** `language:TypeScript` and `language:Python` with the §3.1 bounds; GitHub reported 1,220 and 1,616 matching repositories, and the first 100 of each by stars are committed.
- **Walks.** TypeScript reached 24 acceptances at visit 35, Python at visit 43. Rejections, TypeScript: `licence-not-allowed` 5 (GPL-2.0, AGPL-3.0 ×3, and CC with MIT), `licence-unclassified` 3, `too-few-eligible-files` 3. Python: `licence-not-allowed` 6, `licence-unclassified` 5, `owner-already-selected` 3 (all `openai`), `licence-file-missing` 2, `list-repository` 2, `too-few-eligible-files` 1. No revision was unresolved and no tree was truncated.
- **Licences of the entries** (classifier `m3-licence-classifier-v1`, unchanged): TypeScript MIT 22, Apache-2.0 2; Python MIT 15, Apache-2.0 5, BSD-3-Clause 4. All are `permitted-with-notice`; the project redistributes none.
- **Size.** GitHub size including history: 544,146 KiB TypeScript, 395,638 KiB Python, 939,784 KiB (about 918 MiB) in all, an upper bound on a depth-1 fetch. Eligible paths from the pinned tree listings, before content rules: TypeScript 3,873 paths, 18,159,457 bytes; Python 4,808 paths, 34,981,926 bytes. No oversize path. 22 symbolic links and 3 submodules in the whole trees of the entries, counted as for Go/Rust (`symlinkCount` and `submoduleCount` count every such tree entry, not only those on eligible paths); 2 of the 22 links are on eligible paths (`9001/copyparty`), and they are excluded.
- **Split** (provisional and **expected to change** at acquisition, see item 5 below; §4.2 rule and salt unchanged): 12 + 12 groups per language, 66 unordered held-out searches per language, 132 in all, as for Go/Rust.
  - TypeScript held-out: realworld-apps/realworld, vadimdemedes/ink, solidjs/solid, vuejs/vitepress, tailwindlabs/headlessui, fullcalendar/fullcalendar, bvaughn/react-virtualized, oldj/SwitchHosts, radix-ui/primitives, Molunerfinn/PicGo, vueuse/vueuse, fastapi/full-stack-fastapi-template.
  - Python held-out: deezer/spleeter, huggingface/peft, openai/whisper, MetaCubeX/mihomo, Dao-AILab/flash-attention, psf/requests, swisskyrepo/PayloadsAllTheThings, pallets/flask, joke2k/faker, jhao104/proxy_pool, chubin/cheat.sh, ungoogled-software/ungoogled-chromium.
- **Empty Python files.** 258 of the 4,808 eligible Python paths are 0 bytes (mostly `__init__.py`; 217 of them in TheAlgorithms/Python). On the held-out split it is 18 of 1,429 (1.3%), largest share 2 of 22 in one repository (9.1%). Each would be an `under-16-tokens` exclusion, which counted against the §3.4 bound (5% per language, 25% per repository) until selection rules version 3, which excludes such files outside the bound (below). Non-empty files under 16 tokens cannot be counted before acquisition. TypeScript has no 0-byte eligible path.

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
- **Empty and very short Python files** counted against the §3.4 exclusion bound until selection rules version 3 (below), which excludes them outside it and reports them separately. The held-out split is under it on 0-byte files alone (1.3%), but short non-empty `__init__.py` files are unmeasured. Excluding 0-byte files as a path rule (the tree listing gives sizes) is one option.
- **`.js`, `.mjs`, `.cjs` in the TypeScript split (owner decision).** The draft leaves them out (item 3). Reviewer's view (F4): the frozen stage-1 profile takes them (TSOD-1); the profile's JSX-in-`.js` rule is a recording rule, not a reason to drop every `.js` file, and build output is already covered by the `dist`/`build` and minified-file rules. Leaving `.js` out is acceptable if TS.4 states that it gives no evidence for the `.js` half of stage-1 `ts-tokens`; otherwise include them with the profile's deferral recording.
- **Protocol version field (owner decision).** The manifest and adapter name `m3-eval-draft-10`, which does not contain the TypeScript/Python rules. Reviewer's view (F1): a protocol revision or TS/Python annex with its own version string should carry items 2–5, reviewed by a non-author, and the manifest should then name that version; the field is left unchanged until that decision.
- **What the mechanical rule admits.** As for Go/Rust, popularity decides the pool and the hash decides the order, so the entries include tutorials and collections: `swisskyrepo/PayloadsAllTheThings` (10 eligible paths, at the minimum), `wistbean/learn_python3_spider`, `TheAlgorithms/Python` and `keon/algorithms` (both algorithm collections, both tuning), and `MetaCubeX/mihomo` (a game-API client). `MetaCubeX/mihomo` also passes the one-year push bound only through other branches: its pinned default-branch head (`main`) is dated 2025-02-21, before `pushed:>=2025-12-06`, while the repository-wide push time is 2026-12-05 (checked by `gh api`, review F7). It is the only entry whose pinned head predates the bound. A rule on the pinned head's commit date would remove it; that is a protocol change, the same property exists in the Go/Rust walk, and it is flagged here, not resolved. TypeScript repositories whose code is mostly `.tsx` enter with few `.ts` files (`realworld-apps/realworld` 11, `ionic-team/ionicons` 11, `react-bootstrap/react-bootstrap` 28). Keeping the rule mechanical is this draft's position.
- **The snapshot is not refreshable.** Rerunning the queries later gives different pools; the committed snapshot is what a reviewer reproduces.

## Re-check under selection rules version 2 (protocol draft 5)

Added 2026-12-07; **revised after the [draft-5 review](../../reviews/tspy-draft5-review.md)**, whose findings F1–F3 corrected this section's first version (it expected `postcss/postcss` accepted on guesswork, three entries leaving, and JSX in `bvaughn/react-virtualized`'s `.js` files, which has 76 `.tsx` and 5 `.js` paths). On the owner's direction of 2026-12-07, [protocol draft 5](../evaluation-protocol-ts-py.md) widens the TypeScript split to `.js`, `.mjs`, `.cjs`, `.tsx` and `.jsx` (selection rules version 2, protocol §3.2–§3.4, §4.1, §4.3), routed by extension (`ts-tokens`: `.ts`, `.mts`, `.cts`; `tsx-tokens`: the other five). The manifest and its adapter in this directory are **not changed**: they record the version-1 walk, and still pass (`VALID`, split digest `d2d14810…4e18a9a`).

The review's path counts stand: rule 7 (`compiled-sibling`) keeps its declaration clause (protocol §14, decision on the draft-5 review), so [ts-v2-path-counts.json](ts-v2-path-counts.json) differs from the review's only in its description and digest. Added since the review:
- [ts-v2-dependency-facts.json](ts-v2-dependency-facts.json): for the 27 positions that are accepted or rejected only as `too-few-eligible-files`, every counted `package.json` (outside excluded directories, protocol §3.6) with its path, name and `private` flag, and the keys of its four dependency tables. Read-only `git/trees` and `git/blobs` requests at the pinned revisions; all 358 files parsed.
- [ts-v2-walk-36-55.json](ts-v2-walk-36-55.json): the same facts and the version-2 path counts for walk positions 36 to 55, which the manifest does not pin, at **provisional** revisions (the last default-branch commit at or before 2026-12-06T12:06:27Z, the manifest's latest resolution time) and with GitHub's detected licence in place of the classifier. That commits query is not the snapshot-date head and is not stable over time: it orders by commit date, so pull requests merged later with older commit dates change its answer. For `xyflow/xyflow` it gave `f1f7a4e7` on 2026-12-07 and gives `cfe019ed` on 2026-12-11, while the branch head at the snapshot was `510a0c40` ([below](#regenerated-manifest-under-selection-rules-version-2-2026-12-11), "The snapshot-date heads").
- [verify_ts_v2_recount.py](verify_ts_v2_recount.py): adds R-LINKS (protocol §4.1 rule 1 in walk order, private sub-packages' names left out) and R-CONTINUE (the walk continued from position 36, and the per-profile and per-group floors of the resulting split); `--self-test` builds 15 broken copies.

**Result** (protocol §4.3 has the tables):
- Path rules only: `catppuccin/catppuccin` (24, exactly 10 paths) accepted; `postcss/postcss` (8) and `typescript-cheatsheets/react` (4) stay rejected; `react-bootstrap/react-bootstrap` (35) leaves.
- Dependency links: **4 TypeScript rejections**: `alan2207/bulletproof-react`, `conventional-changelog/commitlint`, `vueuse/vueuse` and `fastapi/full-stack-fastapi-template`, as the review expected; a fifth, `pmndrs/zustand` (38), among the replacements, so 5 replacements as M3 §4.3 counts them, within 8. Without the private-package exception, `bvaughn/react-virtualized` and `JedWatson/react-select` would also be rejected through private sub-packages named `vite` and `storybook`.
- Replacements: walk 35 `react-bootstrap/react-bootstrap`, then, on provisional facts, 37 `xyflow/xyflow`, 39 `tusen-ai/naive-ui` and 40 `lyswhut/lx-music-mobile` (36 is GPL-3.0; 38 `pmndrs/zustand` is linked to `PicGo` and `xyflow`, which declare `zustand`, the name of its private root `package.json`).
- Coverage after links and replacements: held-out `tsx-tokens` 10/12 and TSX/JSX 9/12, both met; tuning `tsx-tokens` 7/12 met, **TSX/JSX 5/12, one group short**; JavaScript below its floor in both. Only two single swaps would meet the tuning TSX/JSX floor, both bringing in `pmndrs/react-three-fiber` (walk 42), in place of `xyflow/xyflow` or `lyswhut/lx-music-mobile`; neither is adopted.

The review's section below records the count before the dependency links were read; its path counts and accepted list stand, and its replacement expectations are superseded by the above.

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

## Regenerated manifest under selection rules version 2 (2026-12-11)

Step 1 of the TS.4 readiness list, and harness change 6 of the [protocol](../evaluation-protocol-ts-py.md#harness-changes-this-protocol-needs). `manifest-proposal-ts-py.json` now records the walk under selection rules version 2 (protocol §3–§4 as frozen at draft 5, digest `133709f1…2a68`), and replaces the version-1 manifest. The protocol text is not changed, so the selection-rules digest recomputes to the same value. Nothing was cloned or acquired, and no source file was read. The walk is mechanical, with no position chosen by hand.

**What the manifest now records.**
- `manifestVersion` `traceweave-m3-corpus-manifest-ts-py-draft-2`; `protocolVersion` `m3-eval-tspy-draft-5`; new fields `selectionRulesVersion` 2 and `selectionRulesDigest` `133709f122dfbe6a28fdc2114bd31b7ef1869250f87927a3a5f540def3402a68`.
- `selection.eligiblePathRules`: the version-2 TypeScript text of §3.2 (eight extensions, `minified-name`, `compiled-sibling`, `empty-file`) and the Python text with `empty-file`.
- Every walk record with facts, in both languages, carries the version-2 path counts and a new `pathRuleExclusions` object: the per-repository count of paths each path rule removed (`empty-file` for both languages, and `minified-name` and `compiled-sibling` for TypeScript). Walk 1 to 35 (TypeScript) and every Python position keep their pinned revisions and licence facts from 2026-12-06.
- The TypeScript walk continues past position 35 under §4.1 rule 1, as §4.3 recounted it, to the 24th acceptance at walk 40. The five dependency-linked rejections are recorded in the walk with `linkedTo` and in `dependencyEdges`.

**How the new facts were read** (read-only `gh api` GETs, authenticated, 2026-12-11):
- recursive `git/trees` listings at the pinned revisions of every walk position with facts (40 TypeScript, 38 Python). None was truncated;
- for walk 36 to 40, the default-branch head from `repos/{owner}/{repo}/branches/{branch}`, then its tree, its root licence files and every counted `package.json`, read as `git/blobs`. That is 5 licence files and 14 `package.json` files, used in memory and not stored. These are the same requests the 2026-12-06 walk made for licences and the 2026-12-07 recount made for `package.json` files.

The facts are committed in [ts-v2-walk-36-40.json](ts-v2-walk-36-40.json) and [py-v2-path-counts.json](py-v2-path-counts.json). The generating script is not kept, as for the earlier walks; the adapter rechecks everything that follows from the committed facts.

**Pinned revisions for walk 36 onward.** These positions were first visited on 2026-12-11. They are resolved as M3 resolved the positions its walk visited after its snapshot: the branch endpoint at the time of the visit, recorded in `resolvedAt`. M3's acquired manifest (implementation repository, `7bd827e`) resolved Go walk 19 and 30 to 38, and Rust walk 40 to 52 except 42 and 50, on 2026-12-02, after its 2026-11-22 snapshot. This is coordinator ruling Q2 below. The pool snapshot, its order and the facts of walk 1 to 35 are unchanged.

**The snapshot-date heads, for comparison.** GitHub's repository Activity API (`repos/{owner}/{repo}/activity`, branch pushes and merges with before and after commits) gives each branch's head at any time. On it, the heads of walk 36, 38, 39 and 40 have not moved since the snapshot, so they equal the pinned revisions. `xyflow/xyflow`'s `main` was at `510a0c40` from 2026-12-02T17:38Z until 2026-12-07T09:33Z. At `510a0c40` it has 372 paths and 1,063,863 bytes, the same licence blob and the same `package.json` facts, so pinning the snapshot-date head would give the same verdicts, links, split and floors (non-author review of PR #55, 2026-12-11). The provisional `f1f7a4e7` is not that head: it is a commit merged on 2026-12-07 that carries an older commit date. If the snapshot-date head is ever wanted, take it from the Activity API, not from the commits query.

**The counting reproduces the committed records.** The path counter used here reproduces, at every position with facts:
- the version-1 `eligiblePathCount`, `eligiblePathBytes`, `oversizePathCount`, `submoduleCount` and `symlinkCount` of the version-1 manifest, in both languages;
- the version-2 counts and path-rule exclusions of `ts-v2-path-counts.json` (walk 1 to 35).

To reproduce them, the rules are applied in the order §3.2 lists them. Rule 3 (`minified-name`) comes before rule 6 (directories), so `socketio/socket.io`'s nine `.min.js` paths count as `minified-name`, eight of them under `dist/`, `client-dist/` or `examples/`. The `package.json` facts read at walk 36, 38, 39 and 40 equal those of the provisional `ts-v2-walk-36-55.json`.

### Changes from the provisional walk

| Walk | Repository | Provisional (2026-12-07) | Pinned (2026-12-11) | Verdict |
| --- | --- | --- | --- | --- |
| 36 | `justjavac/wechat-miniapp-radar` | `45c6c43c`, GPL-3.0 by GitHub | same revision; `LICENSE` classifies as GPL-3.0 | rejected, `licence-not-allowed` (unchanged) |
| 37 | `xyflow/xyflow` | `f1f7a4e7`, 372 paths, 1,063,853 bytes | **`a50bf035`** (head committed 2026-12-10), 374 paths (+2 `.ts`), 1,084,621 bytes; `LICENSE` MIT; dependency keys unchanged | accepted (unchanged) |
| 38 | `pmndrs/zustand` | `e76346b3` | same revision; `LICENSE` MIT | rejected, `dependency-linked` (unchanged) |
| 39 | `tusen-ai/naive-ui` | `ce8dc4d8` | same revision; `LICENSE` MIT | accepted (unchanged) |
| 40 | `lyswhut/lx-music-mobile` | `c7ea485b` | same revision; `LICENSE` Apache-2.0 | accepted (unchanged) |

The classifier agrees with GitHub's detection at all five positions. The only change is `xyflow/xyflow`'s revision and its two added `.ts` paths. No verdict, link, group, split assignment or coverage-floor group count changes. The held-out TypeScript total is 3,304 paths, 2 more than the provisional 3,302.

### The TypeScript list and its replacements

Rejected as `dependency-linked`, in walk order. That is **5 replacements** as `verify_manifest.py` counts them, within the limit of 8. Acquisition counts on from there, so the remaining budget is:

- **TypeScript: 5 of 8 used, at most 3 more.** A fourth acquisition-time rejection stops TypeScript acquisition (M3 §4.3). `catppuccin/catppuccin`, at exactly 10 paths, could take one of the three by itself.
- **Python: 0 used, 2 likely** (`psf/requests` and `pallets/flask`, decided at acquisition), leaving at least 6.

The D6 renewal must say this when it names the replacement limit: "at most 8 per language" includes these 5.

| Walk | Rejected | `linkedTo` (earliest linked acceptance) | Edge (`from` declares `to`) |
| --- | --- | --- | --- |
| 18 | `alan2207/bulletproof-react` | `mswjs/msw` | `bulletproof-react` → `msw` (`msw` in `apps/*/package.json`) |
| 22 | `conventional-changelog/commitlint` | `mswjs/msw` | `msw` → `commitlint` (`@commitlint/cli` in `msw`'s `package.json`) |
| 29 | `vueuse/vueuse` | `mswjs/msw` | `vueuse` → `msw` (`msw` in `vueuse`'s `package.json`; `vuejs/vitepress` also declares `@vueuse/core`, a later link) |
| 30 | `fastapi/full-stack-fastapi-template` | `radix-ui/primitives` | template → `primitives` (`@radix-ui/*` in `frontend/package.json`) |
| 38 | `pmndrs/zustand` | `Molunerfinn/PicGo` | `PicGo` → `zustand` (`zustand` in `PicGo`'s `package.json`; `xyflow/xyflow` also declares it) |

Brought in: walk 35 `react-bootstrap/react-bootstrap`, 37 `xyflow/xyflow`, 39 `tusen-ai/naive-ui` and 40 `lyswhut/lx-music-mobile`.

**The 24 TypeScript entries.**
- Held-out (12): `realworld-apps/realworld`, `vadimdemedes/ink`, `solidjs/solid`, `vuejs/vitepress`, `tailwindlabs/headlessui`, `fullcalendar/fullcalendar`, `bvaughn/react-virtualized`, `oldj/SwitchHosts`, `radix-ui/primitives`, `Molunerfinn/PicGo`, `xyflow/xyflow`, `lyswhut/lx-music-mobile`.
- Tuning (12): `mswjs/msw`, `ionic-team/ionicons`, `socketio/socket.io`, `JedWatson/react-select`, `catppuccin/catppuccin`, `rrweb-io/rrweb`, `codex-team/editor.js`, `airbnb/visx`, `adonisjs/core`, `typeorm/typeorm`, `react-bootstrap/react-bootstrap`, `tusen-ai/naive-ui`.

**Python** keeps its 24 entries, revisions, licences and split. Its dependency files (`pyproject.toml`, `setup.cfg`, `requirements*.txt`) were not read, so Python links are still decided at acquisition (§3.6). The likely replacements stay unconfirmed: `psf/requests` (linked to `cookiecutter/cookiecutter`) and `pallets/flask` (linked to `locustio/locust`).

**Split digest** (provisional): `edbabcc6d12a37c4a850c78bd0395859d302f9c664818686d3b8f72ed8f75e57`, replacing `d2d14810…4e18a9a`. Acquisition can still change it, through:
- the content rules;
- the duplicate-content and fork rules;
- `catppuccin/catppuccin`, which has exactly 10 paths, so losing one file rejects it (A25);
- the Python links.

**Totals** (path rules only): TypeScript held-out 3,304 paths and 17,323,563 bytes; tuning 3,888 paths and 14,107,420 bytes. Python held-out 1,411 and tuning 3,139 paths, with bytes unchanged. GitHub sizes including history total 989,528 KiB.

### Path-rule counts per repository

**TypeScript**, over the 40 visited positions:
- `compiled-sibling` removes 30 paths: 23 in `postcss/postcss`, 2 in `socketio/socket.io`, and 1 each in `solidjs/solid`, `fullcalendar/fullcalendar`, `vueuse/vueuse`, `tusen-ai/naive-ui` and `lyswhut/lx-music-mobile`;
- `minified-name` removes 10: 9 in `socketio/socket.io` and 1 in `lyswhut/lx-music-mobile`;
- `empty-file` removes 3: 1 each in `felixrieseberg/windows95`, `conventional-changelog/commitlint` and `lyswhut/lx-music-mobile`.

**Python, 0-byte paths per entry (decision D4).** This is the per-repository count §14 asked for before the walk was recomputed. Counts are eligible paths without the rule → with it (0-byte paths removed).

| Split | Repository | Paths | 0-byte |
| --- | --- | --- | --- |
| held-out | `deezer/spleeter` | 22 | 0 |
| held-out | `huggingface/peft` | 287 → 285 | 2 |
| held-out | `openai/whisper` | 14 | 0 |
| held-out | `MetaCubeX/mihomo` | 16 | 0 |
| held-out | `Dao-AILab/flash-attention` | 173 → 166 | 7 |
| held-out | `psf/requests` | 21 | 0 |
| held-out | `swisskyrepo/PayloadsAllTheThings` | 10 | 0 |
| held-out | `pallets/flask` | 25 | 0 |
| held-out | `joke2k/faker` | 756 → 752 | 4 |
| held-out | `jhao104/proxy_pool` | 41 → 40 | 1 |
| held-out | `chubin/cheat.sh` | 42 → 40 | 2 |
| held-out | `ungoogled-software/ungoogled-chromium` | 22 → 20 | 2 |
| tuning | `wistbean/learn_python3_spider` | 26 → 23 | 3 |
| tuning | `state-spaces/mamba` | 56 → 45 | 11 |
| tuning | `cookiecutter/cookiecutter` | 21 | 0 |
| tuning | `Evil0ctal/Douyin_TikTok_Download_API` | 225 → 222 | 3 |
| tuning | `pyg-team/pytorch_geometric` | 745 | 0 |
| tuning | `lucidrains/vit-pytorch` | 86 | 0 |
| tuning | `Delgan/loguru` | 20 | 0 |
| tuning | `TheAlgorithms/Python` | 1,567 → 1,350 | 217 |
| tuning | `Zeyi-Lin/HivisionIDPhotos` | 37 | 0 |
| tuning | `locustio/locust` | 55 → 54 | 1 |
| tuning | `keon/algorithms` | 405 | 0 |
| tuning | `9001/copyparty` | 136 → 131 | 5 |

Totals are 258 0-byte paths in the 24 entries (18 held-out, 240 tuning), and 301 over all 38 Python positions with facts. These match the totals the proposal gave. **No Python verdict changes.** Every entry keeps at least 10 eligible paths: `swisskyrepo/PayloadsAllTheThings` has no 0-byte path and stays at exactly 10, and the lowest after the rule is `ungoogled-software/ungoogled-chromium` at 20. Among rejected positions, `satwikkansal/wtfpython` goes from 8 to 7 paths, but it was already rejected on its licence. So the Python walk, entries and split are unchanged, and only the entries' `eligiblePathCount` and the totals move.

### Coverage (protocol §3.4), path level, on the pinned facts

| Split | `tsx-tokens` | TSX/JSX (`.tsx`, `.jsx`) | JavaScript (`.js`, `.mjs`, `.cjs`) |
| --- | --- | --- | --- |
| Held-out | 10/12, 1,248 of 3,304 (37.8%): met | 9/12, 1,006 (30.4%): met | 5/12, 242 (7.3%): not met |
| Tuning | 7/12, 1,199 of 3,888 (30.8%): met | **5/12, 1,100 (28.3%): not met** | 3/12, 99 (2.5%): not met |

These are the provisional figures of §4.3, except that the held-out denominator is 2 larger. The tuning TSX/JSX floor is still one group short; this is owner question 1 of the readiness list. Content rules and TSOD-8 rejections can lower every figure at acquisition.

### Checker changes

**`verify_manifest_ts_py.py`** (harness change 6). `verify_manifest.py` and `manifest.schema.json` are unchanged.
- Pins draft 5's constants: `manifestVersion`, `protocolVersion`, `selectionRulesVersion` and `selectionRulesDigest`.
- Recomputes the selection-rules digest from the protocol file (`E-SELECTION-DIGEST`).
- Pins the version-2 path-rule text.
- Requires `pathRuleExclusions` with each language's rules (`E-PATH-RULES`).
- Cross-checks every walk record's counts and exclusions against the committed recounts (`E-PATH-COUNTS`, `E-PINNED-FACTS`).
- Recomputes §4.1 rule 1 in walk order from the committed `package.json` facts, with the private-package exception, and requires the manifest's link rejections, `linkedTo` and edges to equal the result (`E-LINKS`).

**One departure from `verify_manifest.py`.** That checker allows acquisition-time rejections only in an acquired manifest, so `dependency-linked` rejections could not appear in a proposed one. The adapter admits them in a proposed manifest under three conditions:
- they are TypeScript;
- they are recomputed from the pinned `package.json` files, which §4.3 (version 2) reads before acquisition;
- acquisition reads the same files at the same revisions (§3.6), so it must reach the same result.

Python links, `duplicate-content`, `revision-unresolved`, `tree-truncated` and the content-rule rejections still need an acquired manifest (`E-STATUS`). So does any `eligibleFileCountAfterContentRules` fact: the adapter refuses it in a proposed manifest. Without that, a content-rule rejection could pass under the link exception. A `dependency-linked` position must also pass the walk rules (licence, path minimum, byte limit) on its own facts, because `verify_manifest.py` skips them for link reasons (`E-LINKS`). Acquisition recomputes the links from the fetched `package.json` bytes and stops on any difference (ruling Q3 below).

**The adapter's `--self-test`** builds 56 broken copies, up from 25. It covers:
- the version-1 constants and path text;
- an edited §3;
- missing or wrong `empty-file`, `minified-name` and `compiled-sibling` counts in either language;
- a Python 0-byte path counted as eligible;
- an entry at exactly 10 paths losing one to `empty-file`;
- pinned-fact mismatches;
- the private-package exception, both for sub-packages (`vite`, `storybook`) and for the root (`zustand`);
- a missing declaration;
- the earliest-link rule, edge direction and a dropped edge;
- a Python link rejection before acquisition;
- a content-rule count in a proposed manifest;
- a link rejection that the licence rule, or the path minimum, rejects first;
- the 25 earlier mutations, carried over (adjusted where the regenerated manifest needed it: the older protocol version is now draft 4, and the walk-order swap uses two positions without facts).

**`verify_ts_v2_recount.py`** compares the manifest with the counts of the rules version the manifest pins. Against the version-1 manifest (git history) it still checks the version-1 counts. Against the regenerated manifest it checks the version-2 counts, which repeats the adapter's check on purpose so that the recount checker stands alone. `--v1-manifest PATH` also checks the version-1 counts against the version-1 manifest, given as a file whose SHA-256 must equal that of `manifest-proposal-ts-py.json` at `960fdb0` (`2454cfb5…6904457`), for example `git show 960fdb0:research/drafts/evaluation-corpus/manifest-proposal-ts-py.json`. Its continued walk prints the provisional figures, labelled as frozen in protocol §4.3 (held-out 3,302 paths, against the pinned 3,304). Every mode passes, with 15 of 15 self-test mutations rejected.

### Coordinator rulings (2026-12-11)

Made by the coordinator on the non-author review of PR #55 (2026-12-11), which found nothing blocking and re-derived every fact. These are harness and method rulings. They change no text of protocol §3–§4, and the selection-rules digest is unchanged.
- **Q1, reads.** Reading the root licence files and the counted `package.json` files as git blobs at the pinned revision, in memory, deriving facts only, is within the walk's allowed reads. This adds to the 2026-12-07 ruling on tree listings. No source file is read and nothing is cloned.
- **Q2, revisions for positions visited after the snapshot.** Walk positions 36 onward are pinned at the default-branch head on the day the walk visits them, as M3 did, with `resolvedAt` recorded.
- **Q3, link rejections before acquisition.** TypeScript `dependency-linked` rejections are admitted in a proposed manifest only when recomputed from the pinned `package.json` blobs. Acquisition recomputes them from the fetched bytes and stops on any difference.

Protocol §14's status notes are left as they are, for the next protocol version.

## Selection rules version 3 (2026-12-11)

Protocol draft 6 re-freezes §3–§4 as selection rules version 3, on the owner's decision of 2026-12-11 ([protocol §14](../evaluation-protocol-ts-py.md#selection-rules-version-3-2026-12-11-short-files-outside-the-exclusion-bound)). Version 3 changes only the exclusion bound of §3.3: it counts `lex-error` files only, and `under-16-tokens` files are excluded outside it and reported separately with their file count and token share per language, split and repository. Path rules, dependency rules, walk, entries, revisions and split are version 2's, so nothing in this proposal's walk changes and nothing is re-fetched. The set acquired on 2026-12-11 differs from this manifest's entries by the two Python acquisition-time replacements (`psf/requests` → `soimort/you-get`, `pallets/flask` → `tornadoweb/tornado`; acquired split digest `8b1bfb05…99b0ab`, `eval/tspy/acquisition.json`); version 3 keeps that acquired set.

What changed here:
- `manifest-proposal-ts-py.json`: `protocolVersion` `m3-eval-tspy-draft-6`, `selectionRulesVersion` 3 and `selectionRulesDigest` `7f3ae31481f37c57a3815e48e475302f30618e760c0342d2c74c3b37ab8442ce`, replacing version 2's `133709f1…2a68`. `manifestVersion`, the walk records, the entries and the manifest's split digest (`edbabcc6…f75e57`) are unchanged; the acquired split digest differs, as above.
- `verify_manifest_ts_py.py` pins those three values; its `--self-test` adds the draft-5 protocol version and version 2's number and digest as rejected copies, 59 in all. The checker reads no content-pass record, so it does not see the bound itself; the harness in the implementation repository applies it (protocol harness change 9).
- `verify_ts_v2_recount.py` treats a version-3 manifest as it treats a version-2 one, because version 3 has version 2's path rules.

The earlier notes on empty and short Python files ("Measured" and "What remains open" above) describe the bound as it was under versions 1 and 2: under version 3 those files no longer count against it.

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
