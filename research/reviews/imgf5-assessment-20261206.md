# IMGF.5 status assessment and C++/Rust/Go PDQ agreement check, 2026-12-06

Author-run assessment on one host. Not reviewed. It does not close IMGF.5 and changes no gate status in [ROADMAP.md](../../ROADMAP.md). An independent recheck is the next step.

Publication note: the published commits of this note are path-scrubbed rewrites of the local commits the [recheck](imgf5-recheck-20261206.md) examined. The rewrites are `36cf63a` → `4c55c1a` and `22a21de` → `a6a2024`; before a rebase onto `roadmap-v2`, `22a21de` was `789faa5`. Only local paths, a user name, a thread id and coordination wording were replaced, by placeholders such as `<impl worktree>`, `<spec checkout>`, `<main spec checkout>`, `<build dir>` and `<thread storage>`. [build-cpp.sh](imgf5-assessment-20261206/build-cpp.sh) now reads its build directory from `BUILD_DIR` instead of a hard-coded path. Counts, the scripts' comparison and hashing logic, and every digest are unchanged.

## Summary of measured counts

Identical decoded RGB frames were fed to three bridges. "C++" is ThreatExchange PDQ at `9f627fb1d6d2a4a26c9b5ee1d6ca5e5ccc8e06a2`, built with `-std=c++11 -O2 -fno-fast-math -ffp-contract=off`.

| Input set | C++ = Rust | C++ = Go | Rust = Go | Quality, all three equal |
| --- | --- | --- | --- | --- |
| IMGF.2 vectors (30 × 8 hashes) | **240/240** | **240/240** | **240/240** | **30/30** |
| Frozen `e-img-f-2` synthetic set (1,400 × 8 hashes) | **11,200/11,200** | **11,200/11,200** | **11,200/11,200** | **1,400/1,400** |

There are no mismatches between any two of the three. All four 2-bit differences from the Python reference reported in the first version of this note are C++-equal: C++ gives the same hashes as Rust and Go on each.

The result depends on the C++ build flags. Built with the upstream Makefile's optimisation flags (`-g -std=c++11 -O3`), where Apple clang defaults to `-ffp-contract=on`, the same C++ source differs from Rust and Go by 2 bits on 2/240 vector hashes and 2/11,200 synthetic hashes. That build also matches neither Rust/Go nor the recorded C++ outputs on the two low-quality common-luma arrays. Details are below.

## What the gate needs

[ROADMAP.md](../../ROADMAP.md), IMGF.5 (E): "Two implementations produce identical PDQ hashes and quality scores on the IMGF.2 vectors and the full frozen synthetic set. A ThreatExchange C++ reference build is one of the comparisons." The [work queue](../work-queue.md) row IMGF.5 records it as OPEN, with the earlier curated result of 32/48 hashes and 6/6 quality values against C++ on six common-luma inputs ([pdq-cpp-feasibility](../experiments/pdq-cpp-feasibility/README.md), [six-input diagnosis](pdq-six-input-diagnosis/README.md)).

| Part | Where it is | State on this host, 2026-12-06 |
| --- | --- | --- |
| IMGF.2 vectors | 30 files under ThreatExchange `pdq/data` at `9f627fb1…`, pinned by git blob SHA-1 and SHA-256 in [vectors/pdq-reference.json](../experiments/image-fingerprint/vectors/pdq-reference.json). They are not committed: [fetch_pdq_vectors.py](../experiments/image-fingerprint/fetch_pdq_vectors.py) downloads them to the git-ignored `vectors/pdq-data/`. | An earlier download already sits in the owner's main spec checkout (`<main spec checkout>/research/experiments/image-fingerprint/vectors/pdq-data/`). All 30/30 match both pins. Not downloaded again. |
| Full frozen synthetic set | `e-img-f-2`: 100 catalogue originals, 1,200 edited queries (12 edits), 100 never-enrolled negatives = 1,400 extractions ([RESULTS.md](../experiments/image-fingerprint/results/e-img-f-2/RESULTS.md)). Regenerated from the committed seeded generator and transforms (`twimg/generator.py`, `twimg/transforms.py`, `twimg/decode.py`), unchanged between frozen commit `6f39e50` and `265a7b7` (empty `git diff --stat`). | Regenerated offline with the existing hash-locked venv (CPython 3.14.6, NumPy 2.5.5, Pillow 13.0.0) at `<main spec checkout>/research/experiments/image-fingerprint/.venv`; nothing installed. All 1,400/1,400 encoded inputs equal the SHA-256 recorded in `full-1/catalogue.json` and `full-1/queries.jsonl`, in every run below. Cost with three bridges: 152.6 s wall, 144.5 s user CPU, 517 MB max RSS, at `nice -n 19`. |
| ThreatExchange C++ source | Pinned in [acquisition.json](../experiments/pdq-cpp-feasibility/acquisition.json): 17 files at `9f627fb1d6d2a4a26c9b5ee1d6ca5e5ccc8e06a2`, each with git blob SHA-1, SHA-256 and size, plus `treeSha256` of the GitHub tree listing. | Not on the host at first. Fetched after the owner's 2026-12-06 approval of pinned, named, project-local downloads ("Yes, pinned & named only", as relayed to the assessment author and recorded with the owner's decisions). See below. |

## C++ source acquisition

On 2026-12-06 this task fetched into `<build dir>/te-9f627fb1/`, which is untracked, outside git and project-local:

- `GET https://api.github.com/repos/meta/ThreatExchange/git/commits/9f627fb1d6d2a4a26c9b5ee1d6ca5e5ccc8e06a2`: returned `sha` `9f627fb1d6d2a4a26c9b5ee1d6ca5e5ccc8e06a2`, tree `dbd86e307c396ab13c3d261126732be72163295e`.
- `GET …/git/trees/9f627fb1d6d2a4a26c9b5ee1d6ca5e5ccc8e06a2?recursive=1`: not truncated. Its bytes have SHA-256 `d380f8f8899851fee2c0ba78b95a3ee0c96b397618a1e77196eaed810579702b`, equal to the `treeSha256` recorded in acquisition.json on 2026-11-26.
- The 17 files at the `raw.githubusercontent.com/meta/ThreatExchange/9f627fb1…/` URLs in acquisition.json. **17/17** match their pinned size, git blob SHA-1 and SHA-256, and each blob SHA-1 equals the entry for that path in the fetched commit tree.

The licence is `LICENSE` at the commit, SHA-256 `68ecc6aafbd2a205a1077f86127030898f03091b7dae9d9017325a8702d8668f`. It is byte-identical to the committed [ThreatExchange-LICENSE.txt](../experiments/pdq-cpp-feasibility/ThreatExchange-LICENSE.txt).

Upstream files compiled (unchanged) or included, by SHA-256:

| File | SHA-256 |
| --- | --- |
| `pdq/cpp/hashing/pdqhashing.cpp` | `2013379e258d8d0eb19c46049498aa72705db7a79014d3312b1f11b247fc0c51` |
| `pdq/cpp/hashing/torben.cpp` | `64f1e95edb168a2e07216fae2f7da2f64b3246f6d8c752657eead3142353f09e` |
| `pdq/cpp/common/pdqhashtypes.cpp` | `8c5712de136d2fdcde15d165c2bca982015ffd5bc089393c010662f690ae48a3` |
| `pdq/cpp/downscaling/downscaling.cpp` | `4f7cc18baaebf27650166b4c1569ef8b3faf615abc861d18250573995ba91688` |
| `pdq/cpp/hashing/pdqhashing.h` | `2c9abab5bb03119d3c17410570d13ab0a3e496118a28849196a8c079dac3e6c4` |
| `pdq/cpp/hashing/torben.h` | `d58b25e10d30de4137e53ea869008f911687851a19b5d25c091e56ec5030acf3` |
| `pdq/cpp/common/pdqhashtypes.h` | `06ae688a78cdb17fc0aeb88fec2abdf1cb35d73a38ed49a629af03bf07ae8d72` |
| `pdq/cpp/common/pdqbasetypes.h` | `2f047049969b07351c935e41da1b4c7000af19a354929a3df28d9c4f22b99b4b` |
| `pdq/cpp/downscaling/downscaling.h` | `1238e00188a29035b3440d4405f64fdbe933c5a042cdfef572e8a5ef07e5923a` |

`pdqhamming.cpp`, `pdqutils.cpp` and the Makefile were fetched as pinned but not compiled. The upstream source is not committed here.

## C++ bridge

The committed [bridge.cpp](../experiments/pdq-cpp-feasibility/bridge.cpp) does **not** read the drivers' framing. It reads one `TWLUMA1` file named on the command line, requires integer luma, accepts sides only up to 128, has no `TWRGB1` path, and prints extra fields. [bridge-stream.cpp](imgf5-assessment-20261206/bridge-stream.cpp) is the minimal adaptation; the full diff is in [bridge-stream.diff](imgf5-assessment-20261206/bridge-stream.diff). It:

- reads back-to-back frames from stdin;
- accepts `TWRGB1\0\0` and `TWLUMA1\0` with the same limits as the Rust and Go bridges (side ≥ 32, ≤ 50,000,000 pixels; `TWLUMA1` values must be finite);
- converts RGB with the upstream `facebook::pdq::hashing::fillFloatLumaFromRGB` (R, G, B pointers at offsets 0/1/2, row stride `cols*3`, column stride 3);
- calls upstream `pdqDihedralHash256esFromFloatLuma` unchanged, as before;
- prints `{"quality":…,"hashes":{…}}` in the tw-pdq-bridge form, one line per frame, flushed.

Source SHA-256: `1809dd99dc9cdb478ef22ec3909d8e401bef40bb4e44904f17290caaa25646b6`.

Builds use Apple clang 21.0.0 (clang-2100.1.1.101) under `nice -n 19` via [build-cpp.sh](imgf5-assessment-20261206/build-cpp.sh) (`BUILD_DIR=<build dir> build-cpp.sh OUT FLAGS...`), which links the four upstream `.cpp` files above:

| Build | Flags | Binary SHA-256 |
| --- | --- | --- |
| **reference** (`tw-pdq-bridge-cpp`) | `-std=c++11 -O2 -fno-fast-math -ffp-contract=off -Wall` (the flags of the [six-input diagnosis](pdq-six-input-diagnosis/README.md), which `crates/tw-pdq/src/lib.rs` names as its target) | `96c987361efebfaf9165beb986aa954a1719efcc395aaf406852d9884583a6b9` |
| makeflags (`tw-pdq-bridge-cpp-makeflags`) | `-g -std=c++11 -O3 -Wall` (the upstream Makefile's `CC` and `CCOPT` optimisation flags; Apple clang's default here is `-ffp-contract=on`, read from `clang++ -### -x c++ -O3`) | `ec72a243e11655069eb9b087bc117d0837b3fe2770ec9e638580c738efcc65ad` |

As a sanity check on the bridge and build, the reference build reproduces the C++ outputs recorded on 2026-11-26 in [comparison.json](../experiments/pdq-cpp-feasibility/comparison.json) on the six declared common-luma arrays: **48/48** hashes and **6/6** quality ([six-cpp-build-summary.json](imgf5-assessment-20261206/six-cpp-build-summary.json); `six.py` was given the C++ binary in both slots, so its `rust`/`go` keys both mean C++ there).

## What was run

Implementation worktree `<impl worktree>`, branch `imgf5-agreement` at `3f8db386204ce6167eb742792aca0cb9bbd5ee7e` (equal to `origin/main`; contains `8cabc8a`). No source change. Spec worktree branch `imgf5-assessment` from `265a7b7`. Host: macOS 26.4 arm64. Load average 8–20 throughout; the long evaluation job was running. No test suites were run.

Rust and Go builds, one at a time, with `RUSTFLAGS`, `CARGO_ENCODED_RUSTFLAGS` and `GOFLAGS` unset in the environment and no `[profile]` or rustflags in the workspace `Cargo.toml` or `.cargo/`:

```sh
CARGO_TARGET_DIR=<build dir> \
  nice -n 19 cargo build -p tw-pdq --release --bin tw-pdq-bridge --offline   # rustc 1.97.1, default release profile
cd go && nice -n 19 env GOFLAGS=-mod=mod GOPROXY=off \
  go build -o ../target-imgf5/tw-pdq-bridge-go ./cmd/tw-pdq-bridge          # go1.27.3 darwin/arm64, CGO_ENABLED=1, GOARM64=v8.0
```

Binary SHA-256: Rust `70be0374c40c226ca27eea8d6ef12fd7a2ac5a21360abb9b1b825db2b4a5db75`, Go `4c5d39160e846837a10fc3d9423faf23d6392f1a21fbd18aba2199d30266403d`.

Drivers, kept next to this note in [imgf5-assessment-20261206/](imgf5-assessment-20261206/):

- [agree.py](imgf5-assessment-20261206/agree.py) decodes each input once through the profile decode path (`twimg.decode.decode`), writes the same `TWRGB1` frame to every bridge in lockstep, and compares all 8 dihedral hashes and quality pairwise. It also compares each bridge with a Python reference: for the vectors, the NumPy port (`twimg.pdq_np`) recomputed on the same RGB, which IMGF.2 found equal to the vendored ThreatExchange Python on 30/30; for the synthetic set, the hashes recorded in frozen `full-1`, which V4 found port = vendor on 1,400/1,400. Abstained records keep only their quality, and catalogue entries keep only `orig`, so the hash denominator against the record is 10,242, not 11,200.
- [six.py](imgf5-assessment-20261206/six.py) rebuilds the six declared common-luma arrays from [declared-inputs.json](../experiments/pdq-cpp-feasibility/declared-inputs.json) as `TWLUMA1` frames. It checks each frame's SHA-256 against `inputSha256` in comparison.json (6/6 equal) and compares two bridges with the recorded C++ and Python-port outputs there.

```sh
PY=<main spec checkout>/research/experiments/image-fingerprint/.venv/bin/python
EXP=<spec checkout>/research/experiments/image-fingerprint
DATA=<main spec checkout>/research/experiments/image-fingerprint/vectors/pdq-data
T=<build dir>
A=research/reviews/imgf5-assessment-20261206
nice -n 19 $PY -I -B $A/agree.py vectors   $EXP $DATA $T/release/tw-pdq-bridge $T/tw-pdq-bridge-go vectors3.jsonl   $T/tw-pdq-bridge-cpp
nice -n 19 $PY -I -B $A/agree.py synthetic $EXP -     $T/release/tw-pdq-bridge $T/tw-pdq-bridge-go synthetic3.jsonl $T/tw-pdq-bridge-cpp
# the same two commands with $T/tw-pdq-bridge-cpp-makeflags as the last argument (vectors-mk.jsonl, synthetic-mk.jsonl)
nice -n 19 python3 -I -B $A/six.py research/experiments/pdq-cpp-feasibility $T/release/tw-pdq-bridge $T/tw-pdq-bridge-go
nice -n 19 python3 -I -B $A/six.py research/experiments/pdq-cpp-feasibility $T/tw-pdq-bridge-cpp $T/tw-pdq-bridge-cpp
python3 -I -B $A/six.py research/experiments/pdq-cpp-feasibility $T/tw-pdq-bridge-cpp-makeflags $T/tw-pdq-bridge-cpp-makeflags
```

The first version of this note ran Rust and Go alone. The three-bridge runs repeat every Rust/Go count exactly, so their summaries replace the earlier ones.

Committed summaries:

| Run | Summary file |
| --- | --- |
| reference build, vectors | [vectors-summary.json](imgf5-assessment-20261206/vectors-summary.json) |
| reference build, synthetic set | [synthetic-summary.json](imgf5-assessment-20261206/synthetic-summary.json) |
| makeflags build, vectors | [vectors-cpp-makeflags-summary.json](imgf5-assessment-20261206/vectors-cpp-makeflags-summary.json) |
| makeflags build, synthetic set | [synthetic-cpp-makeflags-summary.json](imgf5-assessment-20261206/synthetic-cpp-makeflags-summary.json) |
| Rust/Go, six arrays | [six-summary.json](imgf5-assessment-20261206/six-summary.json) |
| reference C++ build, six arrays | [six-cpp-build-summary.json](imgf5-assessment-20261206/six-cpp-build-summary.json) |
| makeflags C++ build, six arrays | [six-cpp-makeflags-summary.json](imgf5-assessment-20261206/six-cpp-makeflags-summary.json) |

The per-input outputs are not committed (they are kept outside git by the assessment author, in `<thread storage>/imgf5/`):

| File | Lines | SHA-256 |
| --- | --- | --- |
| `vectors3.jsonl` | 30 | `8137184bb5c4649e4236e4205ee93e04e4b7aefd78efa60cfd2aa4ba72f3ad2e` |
| `synthetic3.jsonl` | 1,400 | `5d86c732b2751f40691b25fd0e413b4ee0c7ecdff55c1737b0d0e0d98ec9ce12` |
| `vectors-mk.jsonl` | 30 | `aa936785720fa9d8b4cd02639dda098899965d29cd7c0d87a8cd3aa635678cb4` |
| `synthetic-mk.jsonl` | 1,400 | `e1d61ade2c60db752c689cf82be37b0f359e5679826f0ec408de7d720bdc8bb1` |

## Measured counts in detail

### Reference C++ build vs Rust vs Go

The table at the top. Quality is equal on 30/30 vectors and 1,400/1,400 synthetic inputs for every pair. There are no hash mismatches in any pair.

### Each implementation vs the Python reference (NumPy port = vendored Python)

| Input set | Rust | Go | C++ reference build | C++ makeflags build | Quality (all) |
| --- | --- | --- | --- | --- | --- |
| IMGF.2 vectors | 238/240 | 238/240 | 238/240 | 240/240 | 30/30 |
| Synthetic set (hashes present in the frozen record) | 10,240/10,242 | 10,240/10,242 | 10,240/10,242 | 10,238/10,242 | 1,400/1,400 |

Every mismatch, with bit distance. Qualities are equal in every row.

| Input | Variant | Rust, Go and C++ reference vs Python | C++ makeflags vs Python | C++ makeflags vs Rust/Go/C++ reference | Quality |
| --- | --- | --- | --- | --- | --- |
| `reg-test-input/labelme-subset/q0003.jpg` (256×256) | rot180 | 2 | 0 | 2 | 3 |
| `reg-test-input/labelme-subset/q0003.jpg` | flipm | 2 | 0 | 2 | 3 |
| `s0000089.jpeg30` | rot270 | 2 | 2 | 0 | 69 |
| `s0000089.jpeg30` | flipx | 2 | 2 | 0 | 69 |
| `s0000075.crop50` | rot90 | 0 | 2 | 2 | 72 |
| `s0000075.crop50` | flipy | 0 | 2 | 2 | 72 |

The four differences from Python found in the first version are equal across Rust, Go and the reference C++ build. The makeflags build differs from the reference build on 2/240 vector hashes and 2/11,200 synthetic hashes. It matches Python on `q0003.jpg`, but adds its own differences from Python on `s0000075.crop50`.

### Six common-luma arrays

| Bridge | vs recorded C++ (2026-11-26) | vs recorded Python port |
| --- | --- | --- |
| Rust, Go | 48/48 hashes, 6/6 quality | 32/48 (1,118 bits on constant127 + 488 on low-contrast = the 1,606 decisions in the [six-input diagnosis](pdq-six-input-diagnosis/README.md)) |
| C++ reference build (fresh) | 48/48, 6/6 | 32/48 |
| C++ makeflags build | 32/48, 6/6 (1,062 bits on constant127, 532 on low-contrast) | 32/48 (988 and 540 bits) |

### Context only: published C++ `reg_test` outputs (different decoder)

On the 8 `reg-test-input/dih` files, Rust and Go are within 10 bits of the published C++ `orig` hash on 8/8 (distances 6, 8, 6, 2, 2, 8, 6, 6), and their quality equals the published value on 8/8 (100). Their 8 dihedral hashes of `bridge-1-original.jpg` are within 10 bits of the published C++ dihedral set on 8/8 (distances 6, 8, 4, 4, 4, 8, 6, 4). This is the IMGF.2 tolerance criterion, not exactness: the vendor used the CImg decoder and this run used the Pillow profile decode.

## Reading of the results

Measured on one host, with one build of Rust and Go and two C++ builds:

- With `-O2 -fno-fast-math -ffp-contract=off`, the ThreatExchange C++ reference, Rust `tw-pdq` and Go `pdq` produce identical hashes and quality on every input the gate names: the 30 IMGF.2 vectors and the 1,400-input frozen synthetic set.
- Exact C++ results on this host depend on floating-point contraction. The upstream Makefile's optimisation flags, under Apple clang's default `-ffp-contract=on`, change 2 hashes by 2 bits on one vector and on one synthetic query. That build agrees with neither the contraction-off build nor Python everywhere.
- The Python reference is a third arithmetic. It differs by 2 bits from the contraction-off implementations on 4/10,482 hashes, and from the makeflags build on 4/10,482. Quality was equal in all comparisons.

## What remains for IMGF.5, and what needs the owner

1. **Independent recheck** (next). The recheck should rebuild from the recorded identities, rerun the commands above and confirm the counts. Everything is one author, one host (macOS arm64) and unreviewed.
2. **Owner decision: which C++ build is "the ThreatExchange C++ reference build".** The gate does not name flags. This run uses the contraction-off flags used for the earlier C++ evidence and targeted by tw-pdq, under which agreement is exact. The upstream Makefile's flags give 2 differing hashes on each input set, so the gate text or protocol should name the flags.
3. **Owner decision: the profile reference for IMGF.2's exact clause.** IMGF.2 pins exactness to the vendored Python reference. Rust, Go and the contraction-off C++ build differ from Python on 4 hashes. If the profile follows the contraction-off C++ arithmetic, the IMGF.2 wording and the NumPy port describe a different reference.
4. **Scope.** Decide whether cross-host or cross-architecture runs (for example x86-64, where FMA contraction defaults differ) are in scope. The gate text does not say.
5. **Provenance of the vector cache.** The 30 files came from an earlier download in the owner's main spec checkout. They were verified against both pins, but their retrieval was not observed by this task.

Not done: test suites, cross-host runs, and any change to IMGF.5's status.
