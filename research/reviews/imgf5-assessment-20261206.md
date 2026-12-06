# IMGF.5 status assessment and Rust/Go PDQ agreement check, 2026-12-06

Author-run assessment on one host. Not reviewed. It does not close IMGF.5 and changes no gate status in [ROADMAP.md](../../ROADMAP.md).

## What the gate needs

[ROADMAP.md](../../ROADMAP.md), IMGF.5 (E): "Two implementations produce identical PDQ hashes and quality scores on the IMGF.2 vectors and the full frozen synthetic set. A ThreatExchange C++ reference build is one of the comparisons." The [work queue](../work-queue.md) row IMGF.5 records it as OPEN, with the earlier curated result of 32/48 hashes and 6/6 quality values against C++ on six common-luma inputs ([pdq-cpp-feasibility](../experiments/pdq-cpp-feasibility/README.md), [six-input diagnosis](pdq-six-input-diagnosis/README.md)).

| Part | Where it is | State on this host, 2026-12-06 |
| --- | --- | --- |
| IMGF.2 vectors | 30 files under ThreatExchange `pdq/data` at `9f627fb1…`, pinned by git blob SHA-1 and SHA-256 in [vectors/pdq-reference.json](../experiments/image-fingerprint/vectors/pdq-reference.json). They are not committed: [fetch_pdq_vectors.py](../experiments/image-fingerprint/fetch_pdq_vectors.py) downloads them to the git-ignored `vectors/pdq-data/`. | An earlier download already sits in the owner's main spec checkout (`<main spec checkout>/research/experiments/image-fingerprint/vectors/pdq-data/`). All 30/30 match both pins. Nothing was downloaded for this assessment. |
| Full frozen synthetic set | `e-img-f-2`: 100 catalogue originals, 1,200 edited queries (12 edits), 100 never-enrolled negatives = 1,400 extractions ([RESULTS.md](../experiments/image-fingerprint/results/e-img-f-2/RESULTS.md)). Regenerated from the committed seeded generator and transforms (`twimg/generator.py`, `twimg/transforms.py`, `twimg/decode.py`), unchanged between frozen commit `6f39e50` and `265a7b7` (empty `git diff --stat`). | Regenerated offline with the existing hash-locked venv (CPython 3.14.6, NumPy 2.5.5, Pillow 13.0.0) at `<main spec checkout>/research/experiments/image-fingerprint/.venv`; nothing installed. All 1,400/1,400 encoded inputs equal the SHA-256 recorded in `full-1/catalogue.json` and `full-1/queries.jsonl`. Cost: 89.3 s wall, 83.1 s user CPU, 534 MB max RSS, at `nice -n 19`. |
| ThreatExchange C++ source | The feasibility package keeps identities only ([acquisition.json](../experiments/pdq-cpp-feasibility/acquisition.json)) and [bridge.cpp](../experiments/pdq-cpp-feasibility/bridge.cpp); its README states that no upstream source subset or binary is bundled. | **Not present.** Spotlight (`mdfind -name pdqhashing.cpp`, `-name torben.cpp`) returned nothing; a name search of the `traceweave*` checkouts and the assessment author's local storage found nothing. The C++ build was not attempted, as the assessment's scope required. `clang++` is present (Apple clang 21.0.0, clang-2100.1.1.101). |

## What was run

Implementation worktree `<impl worktree>`, branch `imgf5-agreement` at `3f8db386204ce6167eb742792aca0cb9bbd5ee7e` (equal to `origin/main`; contains `8cabc8a`). No source change. Spec worktree branch `imgf5-assessment` from `265a7b7`. Host: macOS 26.4 arm64. Load average 8–20 throughout; the long evaluation job was running.

Builds, one at a time, with `RUSTFLAGS`, `CARGO_ENCODED_RUSTFLAGS` and `GOFLAGS` unset in the environment and no `[profile]` or rustflags in the workspace `Cargo.toml` or `.cargo/`:

```sh
CARGO_TARGET_DIR=<build dir> \
  nice -n 19 cargo build -p tw-pdq --release --bin tw-pdq-bridge --offline   # rustc 1.97.1, default release profile
cd go && nice -n 19 env GOFLAGS=-mod=mod GOPROXY=off \
  go build -o ../target-imgf5/tw-pdq-bridge-go ./cmd/tw-pdq-bridge          # go1.27.3 darwin/arm64, CGO_ENABLED=1, GOARM64=v8.0
```

Binary SHA-256: Rust `70be0374c40c226ca27eea8d6ef12fd7a2ac5a21360abb9b1b825db2b4a5db75`, Go `4c5d39160e846837a10fc3d9423faf23d6392f1a21fbd18aba2199d30266403d`. No test suites were run.

Drivers, kept next to this note in [imgf5-assessment-20261206/](imgf5-assessment-20261206/):

- [agree.py](imgf5-assessment-20261206/agree.py) decodes each input once through the profile decode path (`twimg.decode.decode`), writes the same `TWRGB1` frame to both bridges in lockstep, and compares all 8 dihedral hashes and quality. It also compares each bridge with a Python reference: for the vectors, the NumPy port (`twimg.pdq_np`) recomputed on the same RGB, which IMGF.2 found equal to the vendored ThreatExchange Python on 30/30; for the synthetic set, the hashes recorded in frozen `full-1`, which V4 found port = vendor on 1,400/1,400. Abstained records keep only their quality, and catalogue entries keep only `orig`, so the hash denominator against the record is smaller than 8 × 1,400.
- [six.py](imgf5-assessment-20261206/six.py) rebuilds the six declared common-luma arrays from [declared-inputs.json](../experiments/pdq-cpp-feasibility/declared-inputs.json) as `TWLUMA1` frames. It checks each frame's SHA-256 against `inputSha256` in [comparison.json](../experiments/pdq-cpp-feasibility/comparison.json), runs both bridges, and compares them with the **recorded** C++ outputs there. This is a comparison with recorded C++ results, not a C++ build.

```sh
PY=<main spec checkout>/research/experiments/image-fingerprint/.venv/bin/python
EXP=<spec checkout>/research/experiments/image-fingerprint
T=<build dir>
nice -n 19 $PY -I -B agree.py vectors   $EXP <main spec checkout>/research/experiments/image-fingerprint/vectors/pdq-data $T/release/tw-pdq-bridge $T/tw-pdq-bridge-go vectors.jsonl
nice -n 19 $PY -I -B agree.py synthetic $EXP - $T/release/tw-pdq-bridge $T/tw-pdq-bridge-go synthetic.jsonl
nice -n 19 python3 -I -B six.py <spec checkout>/research/experiments/pdq-cpp-feasibility $T/release/tw-pdq-bridge $T/tw-pdq-bridge-go
```

The summaries ([vectors](imgf5-assessment-20261206/vectors-summary.json), [synthetic](imgf5-assessment-20261206/synthetic-summary.json), [six-input](imgf5-assessment-20261206/six-summary.json)) are committed. The per-input outputs are not committed (they are kept outside git by the assessment author, in `<thread storage>/imgf5/`): `vectors.jsonl` SHA-256 `16da2ca0de025c5500219a2ac008b48e0563714d165017e22a50294aa3320903` (30 lines), `synthetic.jsonl` SHA-256 `a4b9556eead6018685a0d05c1c7238c8aa0f65d8634566da4a994d85600c42ea` (1,400 lines, 2.7 MB).

## Measured counts

### Rust `tw-pdq` vs Go `pdq` (two implementations, identical decoded RGB)

| Input set | Hashes equal | Quality equal | Mismatches |
| --- | --- | --- | --- |
| IMGF.2 vectors (30 files × 8 variants) | **240/240** | **30/30** | none |
| Frozen `e-img-f-2` synthetic set (1,400 inputs × 8 variants) | **11,200/11,200** | **1,400/1,400** | none |
| Six declared common-luma arrays (6 × 8) | **48/48** | **6/6** | none |

### Each bridge vs the recorded ThreatExchange C++ outputs (six common-luma inputs)

Rust 48/48 hashes and 6/6 quality values; Go 48/48 and 6/6. Every variant is at 0 bits from the recorded C++ hash, including constant127 (quality 0) and low-contrast (quality 11), where the Python port retains 8/8 mismatches each. Against the recorded Python port, both bridges equal 32/48 hashes; the differences total 1,118 bits on constant127 and 488 bits on low-contrast. That is the 1,606 differing bit decisions that the [six-input diagnosis](pdq-six-input-diagnosis/README.md) attributes to binary32 DCT construction and accumulation.

### Each bridge vs the Python reference (NumPy port = vendored Python)

| Input set | Rust | Go | Quality (both) |
| --- | --- | --- | --- |
| IMGF.2 vectors | 238/240 | 238/240 | 30/30 |
| Synthetic set (hashes present in the frozen record) | 10,240/10,242 | 10,240/10,242 | 1,400/1,400 |

Every mismatch, the same in both bridges:

| Input | Variant | Bits from Python reference | Quality |
| --- | --- | --- | --- |
| `reg-test-input/labelme-subset/q0003.jpg` (256×256) | rot180 | 2 | 3 |
| `reg-test-input/labelme-subset/q0003.jpg` | flipm | 2 | 3 |
| `s0000089.jpeg30` | rot270 | 2 | 69 |
| `s0000089.jpeg30` | flipx | 2 | 69 |

### Context only: published C++ `reg_test` outputs (different decoder)

On the 8 `reg-test-input/dih` files, both bridges are within 10 bits of the published C++ `orig` hash on 8/8 (distances 6, 8, 6, 2, 2, 8, 6, 6), and their quality equals the published value on 8/8 (100). Their 8 dihedral hashes of `bridge-1-original.jpg` are within 10 bits of the published C++ dihedral set on 8/8 (distances 6, 8, 4, 4, 4, 8, 6, 4). This is the IMGF.2 tolerance criterion, not exactness: the vendor used the CImg decoder and this run used the Pillow profile decode.

## Reading of the results

Measured on one host and one build of each binary:

- The two implementations agree exactly with each other on every input the gate names: the 30 IMGF.2 vectors and the 1,400-input frozen synthetic set.
- On the six common-luma arrays, both agree exactly with the recorded C++ outputs, where the Python port does not.
- Both differ from the Python reference by 2 bits on 4 of 10,482 compared hashes. The differences come from one low-quality vector and one jpeg30 query, with qualities equal.

## What remains for IMGF.5, and what needs the owner

1. **The C++ reference build is not done, and it needs a download.** The gate wording requires "a ThreatExchange C++ reference build". No C++ source is on this host. Building it means fetching the pinned `9f627fb1` subset named in [acquisition.json](../experiments/pdq-cpp-feasibility/acquisition.json), which is a download the owner must approve. The recorded C++ outputs used above cover only six integer-luma arrays. They do not cover RGB-to-luma conversion, decoding, the 30 vectors or the 1,400-input set. With source in hand, the same drivers could feed identical `TWRGB1` frames to a C++ bridge. The existing [bridge.cpp](../experiments/pdq-cpp-feasibility/bridge.cpp) would need a check that it accepts the `TWRGB1` framing (not done here). At the measured cost, that run is minutes of CPU.
2. **Owner decision: which arithmetic defines the profile's PDQ.** Rust and Go target C++ binary32 arithmetic (see the crate header in `crates/tw-pdq/src/lib.rs`). IMGF.2's exact clause is written against the vendored Python reference, which the NumPy port met 30/30. The bridges are 238/240 on that clause. If the profile follows C++, IMGF.2's exact clause and the NumPy port describe a different reference, and the four 2-bit differences above are expected rather than defects. This is not established here: it needs the C++ build in item 1.
3. **Review.** This is author-run, one host (macOS arm64), one build per language, and unreviewed. Gate closure would need the C++ comparison, an independent rerun of the counts, and a decision on whether cross-host or cross-architecture runs are in scope (the gate text does not say).
4. **Provenance of the vector cache.** The 30 files came from an earlier download in the owner's main spec checkout. They were verified against both pins, but their retrieval was not observed by this task.

Not done: C++ build, test suites, cross-host runs, and any change to IMGF.5's status.
