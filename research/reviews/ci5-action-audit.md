# Non-author security & network-call-site audit: CI.5 (CI signing action)

- **Date:** 2026-12-07
- **Target:** `tools/ci-signing-action/` and `crates/traceweave/` / `crates/tw-reg/` in the implementation repository (`traceweave`) at commit `61a4e17f53d09e20e1db4e2072eaf93caf0b50ef` (`ci3-two-verifiers`)
- **Design reference:** [`research/drafts/ci-signing-design.md`](../drafts/ci-signing-design.md) (§1.2, §1.3, §2.2, §2.4, §4, §5)
- **Gate:** **CI.5** — "A non-author reads the action and counts network call sites: exactly 1 (the OIDC token request) in the default configuration, 0 private-key bytes on argv or disk, and permissions no wider than §5 for each `publish` value. Every finding has a disposition."
- **Verdict:** **Initial audit (`61a4e17`):** CI.5 not yet met (1 blocking, 4 should-fix, 5 notes). **Confirmation pass (`8078091`, below):** all 5 blocking/should-fix findings resolved — **1 network call site** (`sign.py:80` OIDC token request), **0 private-key bytes** on argv/disk, and **permissions no wider than design §5** (`publish: none`). Gate remains **open** in `ROADMAP.md` solely under the committed-evidence rule until `807809171d39543188400134aeae53ecde6b01cc` is pushed/merged to `connorburgess/traceweave` so a clean clone can recheck it.

## Summary counts

| Check | Result | Detail |
| --- | --- | --- |
| Network call sites (default configuration, `traceweave-path: ""`) | **2** (**fail**; gate requires 1) | 1. `tools/ci-signing-action/action.yml:80` (`cargo build --locked --release` with unvendored crates.io deps and no `--offline`); 2. `tools/ci-signing-action/sign.py:78` (`urllib.request.urlopen` OIDC token request) |
| Network call sites (`sign.py` + `ci_binding.py` + `traceweave` CLI, or prebuilt `traceweave-path`) | **1** (pass) | `tools/ci-signing-action/sign.py:78` (`ACTIONS_ID_TOKEN_REQUEST_URL`) only |
| Conditional network call sites for non-default `publish` modes | **0** | `publish` is not implemented yet (`action.yml` has no `publish` input; `README.md:126`) |
| Private-key bytes on argv, env, temp files, disk, logs, or tracebacks | **0** (pass) | Ephemeral 32-byte Ed25519 seed generated in memory (`sign.py:193`), piped via stdin (`--key-stdin`, `sign.py:190,194`), parsed in memory (`crates/traceweave/src/reg_cmd.rs:242-256`) |
| Permissions vs design §5 | **Pass** (for implemented mode) | `contents: read` + `id-token: write` (`action.yml:6`, `README.md:32`, `examples/traceweave-sign.yml:22-24`); non-default `publish` modes not yet implemented |

---

## 1. Network call-site audit

Every file invoked by `tools/ci-signing-action/action.yml` at `61a4e17f53d09e20e1db4e2072eaf93caf0b50ef` was read line by line:

- `tools/ci-signing-action/action.yml` (105 lines)
- `tools/ci-signing-action/sign.py` (237 lines)
- `tools/ci-signing-action/ci_binding.py` (337 lines)
- `tools/ci-signing-action/README.md` (132 lines) and `tools/ci-signing-action/examples/traceweave-sign.yml` (65 lines)
- `crates/traceweave/src/reg_cmd.rs` (lines 120–260) and `crates/tw-reg/src/{link.rs,crypto.rs}` (plus workspace `Cargo.toml` and `crates/traceweave/Cargo.toml`)

### Enumerated imports, network calls, and subprocesses

| File & line | Construct | Network? | Notes |
| --- | --- | --- | --- |
| `action.yml:80` | `cargo build --locked --release -p traceweave --manifest-path "$root/Cargo.toml"` | **Yes (default config)** | Runs whenever `inputs.traceweave-path` is empty (the default at `action.yml:31`, and omitted in `examples/traceweave-sign.yml:37-39`). At `61a4e17`, `Cargo.toml` / `crates/traceweave/Cargo.toml` depend on external crates.io packages (`serde_json = "=1.0.154"`, `sha2 = "=0.11.1"`, `base64 = "=0.22.1"` via `tw-reg`), there is no `vendor/` directory or `.cargo/config.toml` offline source, and `--offline` is not passed. On a fresh GitHub-hosted runner, Cargo downloads crates from crates.io (**Finding 1, blocking**). |
| `action.yml:105` | `python3 -I -B "$GITHUB_ACTION_PATH/sign.py" "${args[@]}"` | No | Local process; `-I` isolates Python from `PYTHONPATH`, user site-packages, and CWD. |
| `sign.py:25-34` | Imports: `argparse`, `hashlib`, `importlib.util`, `json`, `os`, `subprocess`, `sys`, `urllib.parse`, `urllib.request`, `pathlib.Path` | Only `urllib.request` | Loads `ci_binding.py` from `HERE / "ci_binding.py"` (`sign.py:36-39`). |
| `sign.py:78` | `urllib.request.urlopen(req, timeout=timeout)` in `request_oidc_token` (`sign.py:69-85`) | **Yes (intended)** | **The 1 expected network call site.** Sends GET to `ACTIONS_ID_TOKEN_REQUEST_URL` with percent-encoded `audience=traceweave-ci-v1:<sha256-hex>` and `Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN`, `Accept: application/json`. |
| `sign.py:194` | `subprocess.run(cmd, input=(seed + "\n").encode(), capture_output=True)` (`traceweave register`) | No | Local CLI invocation. `crates/traceweave/src/` and `crates/tw-reg/src/` have 0 network imports or calls (`std::net`, sockets, HTTP clients). |
| `sign.py:211` | `subprocess.run([a.traceweave, "reference", "--bundle", str(bundle_path)], ...)` | No | Local CLI invocation reading `registration.bundle.json`. |
| `ci_binding.py:8-11` | Imports: `base64`, `hashlib`, `json`, `subprocess` | No | Zero network libraries imported. |
| `ci_binding.py:168,170-177` | `git -C <repo_dir> rev-parse ...` and `git -C <repo_dir> ls-tree -r -z --full-tree <commit>` | No | Local read-only git object-store queries. |
| `ci_binding.py:207` | `git -C <repo_dir> cat-file --batch` | No (see Finding 9) | Local read-only blob streaming (in a partial clone with a promisor remote, `GIT_NO_LAZY_FETCH=1` would further guarantee no lazy fetch). |

**Non-default `publish` modes:** Not implemented at `61a4e17` (`action.yml` has no `publish` input; `README.md:126` lists `publish` targets under "Not done yet"). Conditional publish call sites: **0**.

---

## 2. Private-key handling audit

Traced the ephemeral Ed25519 private key from generation to process exit:

1. **Generation (`sign.py:193`):** `seed = os.urandom(32).hex()` draws 32 bytes from the OS CSPRNG into a 64-character lowercase hex string in memory.
2. **Handoff (`sign.py:190,194-195`):** `traceweave register` is invoked with `--key-stdin` (never `--key-hex`). Only `--nonce-hex` is passed on argv; the nonce is public and is written into the signed statement (`crates/tw-reg/src/link.rs:278`). The seed is sent over the child process's stdin pipe via `input=(seed + "\n").encode()` and `del seed` runs immediately on line 195. `seed` is never placed in environment variables, written to disk or temp files, printed to stdout/stderr, or written to `GITHUB_OUTPUT`.
3. **CLI ingestion (`crates/traceweave/src/reg_cmd.rs:188-189,242-256`):** `read_stdin_seed()` reads at most 66 bytes from stdin into `buf`, strips at most one trailing `\n`, decodes 64 lowercase hex digits via `from_lower_hex_exact::<32>`, calls `buf.fill(0)` (line 254), and returns `Result<[u8; 32], Fail>`. Error messages (`"--key-stdin must be 64 lowercase hex digits"`, line 253; `format!("--key-stdin: {e}")`, line 248) never echo stdin bytes.
4. **Signing (`crates/traceweave/src/reg_cmd.rs:222-238`, `crates/tw-reg/src/link.rs:310-315`, `crates/tw-reg/src/crypto.rs:907-935`):** `signing_seed: &[u8; 32]` is used to derive the public key and RFC 8032 signature. Only the public key hex and base64 signature are serialized into the output bundle written to stdout (`--out -`), after which the `traceweave` process exits.
5. **Failure paths (`sign.py:194-197`):** `subprocess.run` does not set `check=True`, so no `CalledProcessError` is raised; non-zero exit raises `Refused` containing only `r.stderr`.

**Count:** **0 private-key bytes** on argv, environment variables, temp files, disk, logs, or error tracebacks. (See Finding 8 for a non-blocking note on volatile in-memory zeroization.)

---

## 3. Permissions audit vs design §5

Design [`ci-signing-design.md`](../drafts/ci-signing-design.md) §5 specifies:

- Minimum permissions: `id-token: write` and `contents: read`.
- `publish: release-asset` and `publish: git-note` add `contents: write`.
- Example workflows must grant no more than the chosen `publish` mode needs.

Comparison at `61a4e17`:

| `publish` value | Design §5 allowed permissions | Action / docs / example at `61a4e17` | Verdict |
| --- | --- | --- | --- |
| `none` (default / run artifact) | `contents: read`, `id-token: write` | `action.yml:6` (`contents: read, id-token: write`); `README.md:32` (`contents: read`, `id-token: write`); `examples/traceweave-sign.yml:22-24` (`contents: read`, `id-token: write`, plus `actions/checkout` with `persist-credentials: false` at lines 31–33 and `actions/upload-artifact` pinned by full SHA at line 57) | **Pass** (no wider than §5) |
| `release-asset` | `contents: write`, `id-token: write` | Not implemented (`README.md:126`) | N/A (audit when added) |
| `git-note` | `contents: write`, `id-token: write` | Not implemented (`README.md:126`) | N/A (audit when added) |
| `trailer-in-tag` | Per design §5 (output-only trailer needs no write permission; tag push needs `contents: write`) | Output-only `commit-trailer` (`action.yml:61-63`, `sign.py:224`), nothing committed or pushed | **Pass** |

---

## 4. Action security, injection, and event-guard audit

- **`${{ inputs.* }}` shell injection (`action.yml:71-72, 86-93`):** Pass. Every `${{ inputs.* }}` and `${{ steps.cli.outputs.path }}` expression is bound via `env:` and double-quoted inside `run: |`. Zero direct `${{ ... }}` interpolation in shell scripts.
- **`GITHUB_OUTPUT` newline injection (`action.yml:76`):** Issue found — `echo "path=$TW_PATH" >> "$GITHUB_OUTPUT"` does not guard against newlines in `inputs.traceweave-path` (**Finding 2, should-fix**). By contrast, `sign.py:111-116` correctly uses a randomized heredoc delimiter.
- **Leading-dash argument ambiguity (`action.yml:96-105`):** Issue found — `--path "$p"` and `--artifact "$f"` (and other options) are passed as separate tokens to `argparse`, so values beginning with `-` are parsed as flags (**Finding 3, should-fix**). In `ci_binding.py:171-172`, `git rev-parse --verify --end-of-options <commit>^{commit}` and `full != commit` properly prevent commit-flag injection. In `sign.py:189`, `--subject f"{name}={path}"` never starts with `-` because `name` is validated to start with `[a-z0-9]`.
- **Forbidden-event guards (`ci_binding.py:27,32-34,43-49`, `sign.py:53-66`):** Pass.
  - Default allow-list is `push,release` (`action.yml:25`, `ci_binding.py:27`).
  - `pull_request`, `pull_request_target`, `pull_request_review*` (via `startswith("pull_request")`), `workflow_run`, and `issue_comment` are unconditionally refused even if passed in `allowed-events` (`sign.py:55-60`).
  - `refs/pull/*` is unconditionally refused (`sign.py:61-63`).
  - `workflow_dispatch` is refused by default (not in `push,release`) and only permitted if explicitly added to `allowed-events`, matching design §4 and Q6.
  - Missing `ACTIONS_ID_TOKEN_REQUEST_URL` or `ACTIONS_ID_TOKEN_REQUEST_TOKEN` is refused before signing (`sign.py:64-66`).
- **Fail-closed cleanup and CLI pinning (`sign.py:208-233`, `action.yml:29-31`):** Two gaps vs design §5 noted in **Findings 4 and 5**.

---

## 5. Findings

1. **`blocking` — Default configuration has a second network call site (`cargo build` without `--offline` or vendored crates) (`tools/ci-signing-action/action.yml:31,80`).**
   - **Evidence:** `inputs.traceweave-path` defaults to `""` (`action.yml:31`; omitted in `examples/traceweave-sign.yml:37-39`). Step `cli` then executes `cargo build --locked --release -p traceweave --manifest-path "$root/Cargo.toml"` (`action.yml:80`). At `61a4e17`, `Cargo.toml` and `crates/traceweave/Cargo.toml` depend on external crates.io packages (`serde_json`, `sha2`, `base64`, etc.), no `vendor/` directory or `.cargo/config.toml` offline source is checked in, and `--offline` is not passed. On a fresh GitHub-hosted runner, `cargo build` fetches crates over the network, bringing the default-configuration network call-site count to **2** instead of the **1** required by Gate CI.5 and design §5 ("It downloads nothing at run time").
   - **Recommended disposition:** Vendor the Rust dependencies and pass `--offline` to `cargo build --locked --offline`, or supply/require a prebuilt `traceweave` binary pinned by SHA-256 (`traceweave-sha256` per design §5), so the default configuration makes strictly 1 network call (the OIDC token request). Re-verify CI.5 after the fix.

2. **`should-fix` — `GITHUB_OUTPUT` newline injection via `inputs.traceweave-path` (`tools/ci-signing-action/action.yml:75-76`).**
   - **Evidence:** `echo "path=$TW_PATH" >> "$GITHUB_OUTPUT"` appends `TW_PATH` verbatim. If `TW_PATH` contains a newline, arbitrary output keys/values can be injected into `$GITHUB_OUTPUT`.
   - **Recommended disposition:** Fail closed if `TW_PATH` contains a newline (or write with a randomized heredoc delimiter as in `sign.py:111-116`) and verify that `TW_PATH` is an executable file.

3. **`should-fix` — Leading-dash argument ambiguity in `action.yml` → `sign.py` (`tools/ci-signing-action/action.yml:96-105`, `tools/ci-signing-action/sign.py:125-136`).**
   - **Evidence:** `action.yml` appends `--path "$p"`, `--artifact "$f"`, `--out-dir ...`, and `--created-at ...` as separate argv items. Python's `argparse` treats option values beginning with `-` (e.g. a file named `-notes.txt` or `--mode`) as flags rather than values.
   - **Recommended disposition:** Pass option values using `=` syntax (`--path="$p"`, `--artifact="$f"`, `--out-dir="${TW_OUT:-$RUNNER_TEMP/traceweave-ci}"`, `--created-at="$TW_CREATED_AT"`, `--traceweave="$TW_BIN"`, `--repo-dir="$GITHUB_WORKSPACE"`, `--allowed-events="$TW_EVENTS"`).

4. **`should-fix` — Non-`Refused` exceptions after writing bundle/binding leave files in `out-dir` (`tools/ci-signing-action/sign.py:208-233`).**
   - **Evidence:** `sign.py` writes `registration.bundle.json` and `ci-binding.json` at lines 209–210 before calling `traceweave reference` with `check=True` (lines 211–212) and `write_outputs` (line 226). The cleanup handler at lines 229–231 catches only `Refused`, so a `CalledProcessError` or `OSError` leaves written records behind in `out-dir`, contrary to design §5 ("produces no record").
   - **Recommended disposition:** Clean up all files in `written` on any exception (e.g., an `except BaseException:` cleanup block) before exiting non-zero.

5. **`should-fix` — Missing `traceweave-sha256` CLI digest verification from design §5 (`tools/ci-signing-action/action.yml:29-31,75-77`).**
   - **Evidence:** Design §5 specifies a `traceweave-sha256` input and fail-closed refusal on digest mismatch (`README.md:128-129` notes this is not done yet). When `inputs.traceweave-path` is provided, `action.yml` executes it without checking its SHA-256 digest.
   - **Recommended disposition:** Add `traceweave-sha256` verification before executing the CLI binary (natural companion to Finding 1).

6. **`note` — `GITHUB_REPOSITORY_ID` check is skipped when unset (`tools/ci-signing-action/sign.py:97-99`).**
   - **Evidence:** `run_repo_id = os.environ.get("GITHUB_REPOSITORY_ID")` skips checking `claims.get("repository_id")` if the variable is empty/unset, whereas `GITHUB_SHA` is required via `env("GITHUB_SHA")` at line 95.
   - **Recommended disposition:** Require `GITHUB_REPOSITORY_ID` via `env("GITHUB_REPOSITORY_ID")` so missing run context fails closed (and update unit tests to set it).

7. **`note` — `isinstance(claims.get("iat"), int)` accepts booleans (`tools/ci-signing-action/sign.py:100`).**
   - **Evidence:** In Python `bool` is a subclass of `int`, so `"iat": true` passes `isinstance(..., int)`.
   - **Recommended disposition:** Check `isinstance(iat, int) and not isinstance(iat, bool)`.

8. **`note` — Best-effort in-memory seed zeroization (`tools/ci-signing-action/sign.py:193-195`, `crates/traceweave/src/reg_cmd.rs:254`, `crates/tw-reg/src/crypto.rs:914-935`).**
   - **Evidence:** 0 private-key bytes touch argv, env, disk, or logs. In RAM, Python `str`/`bytes` are immutable (`del seed` releases the reference without overwriting), `reg_cmd.rs:254` `buf.fill(0)` is a non-volatile write that the compiler may optimize away, and `seed` / Ed25519 scalar temporaries in `crypto.rs` are not explicitly zeroized. Because `traceweave` exits immediately and the OIDC token binds only one signature digest (design §2.2), residual risk is low.
   - **Recommended disposition:** Accept for prototype; optionally adopt volatile zeroization in Rust and wrap `sign.py:193-195` in `try ... finally: del seed`.

9. **`note` — `request_oidc_token` scheme/redirect hardening and `git` lazy-fetch guard (`tools/ci-signing-action/sign.py:69-85`, `tools/ci-signing-action/ci_binding.py:168,207`).**
   - **Evidence:** `urllib.request.urlopen` accepts non-`https://` schemes and follows HTTP redirects by default (Python 3 strips `Authorization` on cross-host redirects, though disabling redirects and requiring `https://` outside explicit test overrides is stricter). In `ci_binding.py`, setting `GIT_NO_LAZY_FETCH=1` on `git` subprocesses prevents any partial-clone promisor remote from triggering an implicit network fetch during `git cat-file --batch`.
   - **Recommended disposition:** Accept for prototype; consider adding `GIT_NO_LAZY_FETCH=1` in `ci_binding.py` and rejecting unexpected URL schemes/redirects in `request_oidc_token`.

10. **`note` — CRLF handling in multiline inputs and additional comment trigger events (`tools/ci-signing-action/action.yml:98-103`, `tools/ci-signing-action/ci_binding.py:32-34`).**
    - **Evidence:** `while IFS= read -r` preserves trailing `\r` if a workflow has CRLF line endings. Separately, `_FORBIDDEN_EVENTS` blocks `pull_request*`, `pull_request_target`, `workflow_run`, and `issue_comment` (matching design §2.4 step 5); `commit_comment` and `discussion_comment` are blocked by the default `push,release` allow-list but not in `_FORBIDDEN_EVENTS`.
    - **Recommended disposition:** Accept for prototype; decide whether `commit_comment` and `discussion_comment` should be added to `_FORBIDDEN_EVENTS`.

---

## Addendum: Confirmation pass on `807809171d39543188400134aeae53ecde6b01cc` (2026-12-07)

- **Target:** `tools/ci-signing-action/` on local implementation branch `ci3-two-verifiers` at commit `807809171d39543188400134aeae53ecde6b01cc` (diff `61a4e17f53d09e20e1db4e2072eaf93caf0b50ef..807809171d39543188400134aeae53ecde6b01cc`).
- **Scope re-verified:** Every line of updated `action.yml` (145 lines) and full diffs of `sign.py`, `README.md`, and `examples/traceweave-sign.yml`; `ci_binding.py` and `crates/traceweave/` / `crates/tw-reg/` are unchanged from `61a4e17`.

### Updated counts & verdicts at `8078091`

| Check | Result | Detail |
| --- | --- | --- |
| Network call sites (default configuration) | **1** (**pass**) | `tools/ci-signing-action/sign.py:80` (`urllib.request.urlopen` OIDC token request to `ACTIONS_ID_TOKEN_REQUEST_URL`). `cargo build` is completely removed from `action.yml`; step `cli` (`action.yml:71-111`) runs only local file checks and stdlib SHA-256 verification. |
| Conditional network call sites for non-default `publish` modes | **0** | `publish` remains unimplemented (`publish: none` only). |
| Private-key bytes on argv, env, temp files, disk, logs, or tracebacks | **0** (**pass**) | Unchanged `--key-stdin` pipe (`sign.py:232-237`, `crates/traceweave/src/reg_cmd.rs:242-256`). |
| Permissions vs design §5 | **Pass** | `contents: read` + `id-token: write` (`action.yml:6`, `README.md:34`, `examples/traceweave-sign.yml:22-24`, `persist-credentials: false`). |

### Finding disposition check

1. **Finding 1 (`blocking`) — Resolved.** `action.yml` no longer invokes `cargo build`. Both `traceweave-path` and `traceweave-sha256` are `required: true` (`action.yml:29-34`), and `examples/traceweave-sign.yml:42-43,50-51` and `README.md:31-33` document supplying a pre-built, SHA-256-pinned binary. Network call-site count in the default configuration is now strictly **1** (`sign.py:80`).
2. **Finding 2 (`should-fix`) — Resolved.** `action.yml:79-94` rejects empty strings, LF, and CR in `TW_PATH` and `TW_SHA256`, checks `[ -f "$TW_PATH" ] && [ -x "$TW_PATH" ]`, and writes `GITHUB_OUTPUT` using a randomized `TW_EOF_<16-hex>` heredoc delimiter (`action.yml:110-111`). `sign.py:134-145` additionally rejects CR in any output, rejects LF in single-line outputs, and guards against delimiter collision in `commit-trailer`.
3. **Finding 3 (`should-fix`) — Resolved.** `action.yml:128-145` passes every CLI option in `--opt="$val"` form (`--traceweave=`, `--traceweave-sha256=`, `--out-dir=`, `--mode=`, `--repo-dir=`, `--allowed-events=`, `--artifact=`, `--path=`, `--created-at=`), eliminating leading-dash `argparse` flag ambiguity.
4. **Finding 4 (`should-fix`) — Resolved.** `sign.py:171-176,274-280` extracts `cleanup()` and invokes it on both `Refused` and `BaseException`, removing all files in `written` on any failure.
5. **Finding 5 (`should-fix`) — Resolved.** `traceweave-sha256` is required (`action.yml:32-34`), validated as 64 lowercase hex characters, and verified via `hmac.compare_digest` in both `action.yml:95-109` and `sign.py:111-127,180` before the CLI is executed.
6. **Findings 6–10 (`note`) — Dispositioned (non-blocking).** Finding 10's CRLF stripping was also applied (`action.yml:137,141`). Findings 6–9 and the comment-trigger note in Finding 10 remain accepted non-blocking notes for the prototype.

### Gate CI.5 status

All technical criteria of Gate **CI.5** pass on commit `807809171d39543188400134aeae53ecde6b01cc` with **0 blocking findings** and every finding dispositioned. Under the `ROADMAP.md` committed-evidence rule ("A gate is **met** only when its evidence is committed, so someone who did not do the work can recheck it from a clean clone"), `CI.5` remains **open** in `ROADMAP.md` until `807809171d39543188400134aeae53ecde6b01cc` (or a descendant with no regressions in `tools/ci-signing-action/`) is pushed/merged to `connorburgess/traceweave`.
