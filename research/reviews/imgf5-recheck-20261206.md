# IMGF.5 independent recheck, 2026-12-06

Recheck of [imgf5-assessment-20261206.md](imgf5-assessment-20261206.md) (spec commit `789faa5`, published as `a6a2024`) by a lane that did not do that work. Same host as the author. This note changes no gate status in [ROADMAP.md](../../ROADMAP.md).

Publication note: the published commits are path-scrubbed rewrites of the local commits this recheck examined and wrote. The author's `789faa5` (later `22a21de`) is published as `a6a2024`, and this note's `91070c2` (later `827639f`) as `e1a09fb`. Only local paths were replaced, by placeholders such as `<recheck build dir>`, `<recheck impl worktree>` and `<main spec checkout>`. Counts, the scripts' logic and every digest are unchanged.

## Result

Every count in the assessment reproduces, and every per-input output file is byte-identical to the author's recorded SHA-256.

| Input set | C++ (`-O2 -fno-fast-math -ffp-contract=off`) = Rust | C++ = Go | Rust = Go | Quality, all three equal |
| --- | --- | --- | --- | --- |
| IMGF.2 vectors (30 × 8 hashes) | **240/240** | **240/240** | **240/240** | **30/30** |
| Frozen `e-img-f-2` synthetic set (1,400 × 8 hashes) | **11,200/11,200** | **11,200/11,200** | **11,200/11,200** | **1,400/1,400** |

With the upstream Makefile flags (`-g -std=c++11 -O3`, contraction on by default), C++ differs from Rust and Go on 2/240 vector hashes and 2/11,200 synthetic hashes, 2 bits each, as the assessment says. Two extra builds show the cause is floating-point contraction alone, not `-O3` (see [The -O3/FMA claim](#the--o3fma-claim)).

I found no disagreement with the assessment's measured counts. My disagreements are small and about records, not results: the tree-listing pin depends on the HTTP client, the brief's venv path has no NumPy, and the Go and C++ binary SHA-256s are not reproducible across checkouts. Each is below.

## What I rebuilt

Host: Apple M5 Pro, macOS 26.4, arm64. Load average 6–11 during runs; the M3 evaluation job was running. Every build and run used `nice -n 19`, one at a time. No test suites.

**ThreatExchange C++ source.** Fetched again into my own directory `<recheck build dir>/te-src/` with [fetch.py](imgf5-recheck-20261206/fetch.py), under the owner's 2026-12-06 approval of pinned, named downloads. It reads the URLs from [acquisition.json](../experiments/pdq-cpp-feasibility/acquisition.json) and asserts each one is the raw URL for its path at the pinned commit.

- Commit `9f627fb1d6d2a4a26c9b5ee1d6ca5e5ccc8e06a2` resolves to tree `dbd86e307c396ab13c3d261126732be72163295e`, as the assessment records.
- **17/17** files match their pinned size, SHA-256 and git blob SHA-1, and each blob SHA-1 equals the entry for that path in the fetched commit tree. The SHA-256s of the nine compiled or included files equal the assessment's table.
- The tree listing fetched with Python `urllib` hashed to `c9657d03…`, **not** the recorded `treeSha256` `d380f8f8…`. Fetched again with `curl`, with and without `Accept: application/vnd.github+json`, it hashes to `d380f8f8…`. The two responses parse to equal JSON (1,097 entries). GitHub pretty-prints the JSON for some clients and minifies it for others. The content agrees; the byte pin is client-dependent.

**Implementation.** Worktree `<recheck impl worktree>`, detached at `origin/main` = `3f8db386204ce6167eb742792aca0cb9bbd5ee7e`. No source change. No `.cargo/` directory, no `[profile]` or rustflags in `Cargo.toml`, and `RUSTFLAGS`, `CARGO_ENCODED_RUSTFLAGS` and `GOFLAGS` unset.

| Binary | Toolchain and flags | SHA-256 | Same as the author's? |
| --- | --- | --- | --- |
| Rust `tw-pdq-bridge` | rustc 1.97.1, `cargo build -p tw-pdq --release --bin tw-pdq-bridge --offline` | `70be0374c40c226ca27eea8d6ef12fd7a2ac5a21360abb9b1b825db2b4a5db75` | yes, byte-identical |
| Go `tw-pdq-bridge` | go1.27.3 darwin/arm64, `GOFLAGS=-mod=mod GOPROXY=off go build`, CGO_ENABLED=1, GOARM64=v8.0; embedded `vcs.revision=3f8db38…`, `vcs.modified=false` | `8bb26513311a6454d9fef0a503ff4eff73e70b94de195e779fd5d8a8e58077a2` | no (author `4c5d3916…`) |
| C++ reference | Apple clang 21.0.0 (clang-2100.1.1.101), `-std=c++11 -O2 -fno-fast-math -ffp-contract=off -Wall` | `21c974b5dc7daf9eecb3d42236519d7c7b46072b8e7379fddc651f5e0f33ecb1` | no (author `96c98736…`) |
| C++ makeflags | same clang, `-g -std=c++11 -O3 -Wall` | `038b0e442956bb88f9b3f895b5b69993b6d89395b433f3712dcd55105e4a8d8e` | no (author `ec72a243…`) |
| C++ `-O3`, contraction off | `-g -std=c++11 -O3 -ffp-contract=off -Wall` | `2044baad1429a118ff18cb77a53a0d6973438a06f1c1bbe9db691b2830b01c02` | new build |
| C++ `-O2`, contraction on | `-std=c++11 -O2 -fno-fast-math -ffp-contract=on -Wall` | `e9dea68e5e61ae2c402449815fd9a7769175dbbb44fbce504ecd3d3ab64ecca9` | new build |

The Go and C++ binaries differ from the author's. I did not investigate why. The likely cause is build paths embedded in the binaries (Go without `-trimpath`; C++ object and source paths in the link). The outputs are what the gate needs, and they are byte-identical (below). The binary SHA-256s are therefore not a reproducibility pin for these two languages.

All four C++ builds compile the author's committed [bridge-stream.cpp](imgf5-assessment-20261206/bridge-stream.cpp) (SHA-256 `1809dd99…`, as recorded) with the four upstream `.cpp` files that [build-cpp.sh](imgf5-assessment-20261206/build-cpp.sh) names. I ran my own `clang++` command, not build-cpp.sh, because that script hard-codes the author's paths.

## Review of bridge-stream.cpp

Applying the committed [bridge-stream.diff](imgf5-assessment-20261206/bridge-stream.diff) to the committed [bridge.cpp](../experiments/pdq-cpp-feasibility/bridge.cpp) with `patch` reproduces bridge-stream.cpp byte for byte. I read the diff against the upstream headers:

- `fillFloatLumaFromRGB(&px[0], &px[1], &px[2], rows, cols, cols*3, 3, a.data())` matches the upstream signature (`pRbase, pGbase, pBbase, numRows, numCols, rowStride, colStride, luma`, `pdq/cpp/hashing/pdqhashing.cpp:71`) for interleaved row-major RGB. This is the same upstream code path the vendor's own RGB hashers use.
- `pdqDihedralHash256esFromFloatLuma` is called with the argument order of `pdqhashing.h:79–96`; output names are in the same order as the Rust bridge's output (`orig, rot90, rot180, rot270, flipx, flipy, flipp, flipm`).
- Hex output: words `w[15]` down to `w[0]`, 4 hex digits each, as in the earlier bridge. `quality` is printed after `std::dec`, which fixes the sticky `std::hex` the loop would otherwise leave on the next frame's quality. The equal quality counts below confirm it.
- Limits match the Rust bridge's: side ≥ 32, ≤ 50,000,000 pixels; `TWLUMA1` values must be finite. The old bridge's integer-luma and ≤ 128 restrictions are gone, as needed for the full-size vectors.
- End of stream: a clean EOF exits 0. A partial header (4 bytes) and a header with no payload exit 2 with an error, which I checked by hand. Any argument exits 2 without a message. That is harmless for this use.

I found no correctness problem.

## What I ran

Python: the spec venv the brief names, `<main spec checkout>/.venv`, has no NumPy, so it cannot run the drivers. I used the same venv as the author, `<main spec checkout>/research/experiments/image-fingerprint/.venv` (CPython 3.14.6, NumPy 2.5.5, Pillow 13.0.0). Nothing was installed.

The generator and transforms are unchanged between frozen commit `6f39e50` and this branch: `git diff --stat 6f39e50 HEAD -- research/experiments/image-fingerprint/twimg/` is empty.

**Vector cache.** I did not download the 30 vectors again. [vecs.py](imgf5-recheck-20261206/vecs.py) checks the existing cache in `<main spec checkout>/research/experiments/image-fingerprint/vectors/pdq-data/` against [pdq-reference.json](../experiments/image-fingerprint/vectors/pdq-reference.json) and against the tree listing I fetched myself. **30/30** match their pinned SHA-256 and git blob SHA-1, and each blob SHA-1 equals the upstream tree entry for `pdq/data/<path>` at `9f627fb1`. Because git blob IDs are content addresses, this ties the cached bytes to the upstream commit without depending on how the cache was filled.

**Runs.** The committed [agree.py](imgf5-assessment-20261206/agree.py) and [six.py](imgf5-assessment-20261206/six.py), unchanged, with my binaries:

| Run | Wall / user CPU / max RSS | Per-input output SHA-256 | Equal to the author's? |
| --- | --- | --- | --- |
| vectors, C++ reference | 3.5 s / 2.2 s / 222 MB | `8137184b…f3ad2e` | yes (`vectors3.jsonl`) |
| vectors, C++ makeflags | 2.7 s / 2.2 s / 231 MB | `aa936785…78cb4` | yes (`vectors-mk.jsonl`) |
| synthetic, C++ reference | 144.5 s / 140.9 s / 512 MB | `5d86c732…9ce12` | yes (`synthetic3.jsonl`) |
| synthetic, C++ makeflags | 147.6 s / 143.3 s / 526 MB | `e1d61ade…8bb1` | yes (`synthetic-mk.jsonl`) |
| vectors, C++ `-O3` contraction off | — | `8137184b…f3ad2e` | equal to the reference-build run |
| vectors, C++ `-O2` contraction on | — | `aa936785…78cb4` | equal to the makeflags run |

In both synthetic runs, agree.py regenerated the set and found **1,400/1,400** encoded inputs equal to the SHA-256 in frozen `full-1` (`bytesSha256EqualRecorded`). The four agree.py summaries equal the committed [vectors-summary.json](imgf5-assessment-20261206/vectors-summary.json), [synthetic-summary.json](imgf5-assessment-20261206/synthetic-summary.json), [vectors-cpp-makeflags-summary.json](imgf5-assessment-20261206/vectors-cpp-makeflags-summary.json) and [synthetic-cpp-makeflags-summary.json](imgf5-assessment-20261206/synthetic-cpp-makeflags-summary.json) in every field except `elapsedSeconds`. The three six.py runs (C++ reference, C++ makeflags, Rust/Go) equal [six-cpp-build-summary.json](imgf5-assessment-20261206/six-cpp-build-summary.json), [six-cpp-makeflags-summary.json](imgf5-assessment-20261206/six-cpp-makeflags-summary.json) and [six-summary.json](imgf5-assessment-20261206/six-summary.json) in every field except `elapsedSeconds`. Those are 48/48 and 6/6 against the recorded 2026-11-26 C++ for the reference build and Rust/Go, and 32/48 and 6/6 for the makeflags build.

**Independent counting.** Rather than rely on agree.py's tallies, [count.py](imgf5-recheck-20261206/count.py) re-counts every pair from the per-input JSONL files. Its output is [counts.txt](imgf5-recheck-20261206/counts.txt). Separately, the `ref` field in the synthetic output equals the `pdq` entry of frozen `full-1` on 1,400/1,400 records, and the run's IDs are exactly the 1,400 record IDs.

| Pair | Vectors, ref build | Vectors, makeflags | Synthetic, ref build | Synthetic, makeflags |
| --- | --- | --- | --- | --- |
| Rust = Go | 240/240 | 240/240 | 11,200/11,200 | 11,200/11,200 |
| C++ = Rust | 240/240 | 238/240 | 11,200/11,200 | 11,198/11,200 |
| C++ = Go | 240/240 | 238/240 | 11,200/11,200 | 11,198/11,200 |
| Rust or Go = Python reference | 238/240 | 238/240 | 10,240/10,242 | 10,240/10,242 |
| C++ = Python reference | 238/240 | 240/240 | 10,240/10,242 | 10,238/10,242 |
| Quality, every pair | 30/30 | 30/30 | 1,400/1,400 | 1,400/1,400 |

The differing hashes are the six the assessment lists, each 2 bits: `q0003.jpg` rot180/flipm (quality 3), `s0000089.jpeg30` rot270/flipx (quality 69) and `s0000075.crop50` rot90/flipy (quality 72).

## The -O3/FMA claim

The claim is that the makeflags build differs because Apple clang contracts multiply-adds into fused instructions by default, not because of `-O3`. It holds on the vectors:

- `clang++ -### -x c++ -O3 -c /dev/null` passes `-ffp-contract=on` to the compiler front end when no contraction flag is given.
- Fused multiply-add instructions (`fmadd`, `fmsub`, `fnmadd`, `fnmsub`) in the disassembly of each whole binary: reference build 0, `-O3` contraction off 0, `-O2` contraction on 84, makeflags (`-O3`, default on) 132.
- On the vectors, `-O3` with contraction off gives output byte-identical to the reference build (240/240 with Rust and Go). `-O2` with contraction on gives output byte-identical to the makeflags build (the same 2 differing hashes on `q0003.jpg`).

So, on the vectors, contraction decides the result and the optimisation level does not. I did not run the two extra builds on the synthetic set. The Rust and Go sources avoid contraction on purpose: Go wraps every product and sum in explicit `float32(...)` "to prevent FMA contraction" (`go/internal/pdq/pdq.go:215–238`, `413–414`). Rust evaluates luma as two separate products then a sum (`crates/tw-pdq/src/lib.rs:211–234`), and rustc does not contract floating-point operations by default.

## Verdict

On this evidence, IMGF.5 can be recorded as **met**, if the record names its scope and build. Suggested wording:

> Met on one host (Apple M5 Pro, macOS 26.4, arm64): ThreatExchange C++ PDQ at `9f627fb1…`, built with Apple clang 21.0.0 (clang-2100.1.1.101) `-std=c++11 -O2 -fno-fast-math -ffp-contract=off`, Rust `tw-pdq` (rustc 1.97.1, release) and Go `pdq` (go1.27.3), at implementation `3f8db38`. They produce identical hashes and quality on 240/240 and 30/30 IMGF.2 vector values and 11,200/11,200 and 1,400/1,400 synthetic values, on identical decoded RGB. The decisive C++ flag is `-ffp-contract=off`. With the upstream Makefile flags (contraction on), C++ differs on 2/240 and 2/11,200 hashes. Cross-host and cross-architecture: not tested. Author run `a6a2024`; recheck `e1a09fb`.

The gate text is met as written: three implementations, one of them a ThreatExchange C++ build, agree exactly on both named input sets. Without the flags in the wording, "met" would overstate the result, because the vendor's own default build does not agree.

Limits on this recheck's independence: same host, same Python venv, same vector cache (checked by content address), same driver scripts (reviewed, and counts re-derived from raw outputs), and the author's bridge-stream.cpp (reviewed). The C++ source, the Rust, Go and C++ builds, the synthetic regeneration and all runs are my own.

## The author's four owner decisions

1. **Which C++ build counts as "the ThreatExchange C++ reference build".** I agree it must be named. My view: name `-ffp-contract=off` (with `-fno-fast-math`) in the gate record or protocol, and record the Makefile-default result next to it as measured. Contraction is a compiler choice that the C++ source does not request. With it off, three independent codebases agree exactly, and Rust and Go are written to forbid it. The `-O` level did not matter on the vectors (not tested on the synthetic set).
2. **The profile reference for IMGF.2's exact clause.** This needs the owner. IMGF.2 is recorded as met for the NumPy port, which equals the vendored Python. Rust, Go and contraction-off C++ differ from that Python on 4 of 10,482 compared hashes (2 bits each; quality equal). So, as written, the IMGF.2 exact clause would not hold for Rust or Go as "the profile's implementation". IMGF.5's own text does not depend on this. My view: do not reopen IMGF.2's recorded status, since it measured the port. Make a dated decision on whether the profile's normative exact arithmetic is the contraction-off C++ (which three implementations agree on) or the vendored Python. Then align the IMGF.2 wording and the port's role with that decision.
3. **Cross-host or cross-architecture scope.** My view: record IMGF.5 with "cross-host: not tested", as IMGF.4 does, and treat an x86-64 or Linux run as a separate follow-up, not part of this gate. Contraction defaults differ by compiler and target, so the flag naming in decision 1 matters more there.
4. **Provenance of the vector cache.** Largely resolved by this recheck. The 30 cached files' git blob SHA-1s equal the entries in the upstream commit tree I fetched myself (30/30), which ties their content to `9f627fb1` regardless of how the cache was filled. I see no need for a fresh download.

## Smaller findings for the record

- `treeSha256` in acquisition.json hashes the GitHub API response bytes, which vary by client (pretty-printed for `curl`, minified for Python `urllib`). Pinning the git tree object ID `dbd86e307c396ab13c3d261126732be72163295e`, or recording the client, would make it reproducible.
- The brief names `<main spec checkout>/.venv` for the synthetic set, but that venv has no NumPy. The image-fingerprint venv is the one that works.
- Go and C++ binary SHA-256s are not reproducible across checkout paths (Rust's is). Record outputs, not binaries, as the reproducibility evidence, or build Go with `-trimpath`.
- build-cpp.sh hard-codes the author's worktree paths. It is a record of the command, not a reusable script.

Not done: test suites, cross-host runs, the two extra C++ builds on the synthetic set, and any change to IMGF.5's status. Per-input outputs are kept outside git in `<recheck build dir>/runs/`.
