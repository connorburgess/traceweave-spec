# IMGF.6 evaluation protocol: real-image false-match and transformation measurement

Protocol version: `imgf6-eval-draft-3`. Status: **draft 3; owner decisions D1–D7 recorded (2026-12-12, [§14](#14-owner-decisions)); rulings on the open selection-rule choices made by the coordinator as the owner's delegate, reviewed by a non-author, revised and accepted (2026-12-12, [§14](#coordinator-rulings-on-the-step-0-choices-2026-12-12)); selection-rules digest not yet computed; not frozen; not run; no real images acquired.** Draft 1 (`imgf6-eval-draft-1`, 2026-12-10) was merged as `bd1bfbe` (PR #41); draft 2 (`imgf6-eval-draft-2`, owner decisions D1–D7) was merged as `89d6379` (PR #70). Roadmap gate IMGF.6 ([roadmap](../../ROADMAP.md), later-profile table; [work queue](../work-queue.md)). Profiles under test: [extraction-profile-image.md](extraction-profile-image.md) (`draft-2`) and [extraction-profile-image-draft3.md](extraction-profile-image-draft3.md) (`draft-3`, explicit ISCC normalization), together with the IMGF.5 exact PDQ arithmetic findings ([assessment](../reviews/imgf5-assessment-20261206.md), [recheck](../reviews/imgf5-recheck-20261206.md)). Prior synthetic contract check: [image-experiment-protocol.md](image-experiment-protocol.md) (`e-img-f-2`). Evidence: [lane 08](../lanes/08-evidence-review.md), [lane 10](../lanes/10-evidence-review.md) and its [report audit](../lanes/10-report-audit.md). Follows the pre-registration structure of [evaluation-protocol.md](evaluation-protocol.md) (`m3-eval-draft-10`).

The freeze has two stages (§2):
- **Selection-rules digest** (SHA-256): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as the SHA-256 of the bytes of this file from the first byte of the line whose entire content before LF is `## 3. Real-image corpus and licence criteria` up to, not including, the first byte of the line whose entire content before LF is `## 5. Tuning and threshold selection`. Filled in at Step 0, before any corpus acquisition.
- **Protocol digest** (SHA-256, self-excluding): `0000000000000000000000000000000000000000000000000000000000000000` (all zeros: **not frozen**). Computed as the SHA-256 of this file's bytes with the 64 hex digits on this line replaced by 64 zeros (with the selection-rules digest above included as filled in). Filled in at Step 6, before the first tuning run.

This is a research protocol draft. It changes nothing in `spec/`, `schemas/`, `profiles/` or `test-vectors/`, changes no gate status in `ROADMAP.md`, and closes no gate. **No real images have been downloaded, acquired, hashed, or inspected.** Corpus acquisition remains strictly owner-gated under `ROADMAP.md`. The owner decided D1–D7 in [§14](#14-owner-decisions) on 2026-12-12; acquisition still needs the owner's second sign-off, on the reviewed list of image records (Step 1), before any image is downloaded.

---

## 0. Question, answer form, and scope

### 0.1 Exact research question (R gate IMGF.6)

[ROADMAP.md](../../ROADMAP.md) defines **IMGF.6** as a type **R** (research) gate:

> Any at-scale false-match measurement of our own: a held-out real image set, a frozen threshold, and per-query false matches against a stated catalogue size, each with its denominator. Owner-gated (real image sets); open until approved and run.

This protocol translates that criterion into a single pre-registered decision question, answered **separately for each extractor** (PDQ and ISCC Content-Code Image v0, never pooled):

> Under a frozen extraction profile, a frozen Hamming-distance threshold chosen solely on a disjoint tuning split, and a pre-registered operational false-alarm budget $p / q$ per query against a stated held-out catalogue size $M$, is the measured per-query false-match rate on held-out unrelated real images at or below $p / q$?

### 0.2 Answer form

Because IMGF.6 is an **R** gate, both outcomes close the research question validly once committed evidence and independent reproduction exist:

- **`met`** (per extractor): the measured held-out false-alarm count $A$ out of $N$ eligible held-out negative queries satisfies exact integer arithmetic $A \times q \le N \times p$, and every validity, ancestry, eligibility, abstention-cap, and cross-implementation agreement check passes (§12).
- **`negative-result`** (per extractor): $A \times q > N \times p$, with all validity, ancestry, eligibility, abstention-cap, and cross-implementation checks passing. A negative result is valid research evidence, not a failed run.
- **`error`** (no verdict, exit 2): any prerequisite, ancestry, freeze, eligibility bound, abstention cap, cross-implementation parity, or resource-abort check fails (§12).

Recall across the transformation ladder (§6) is reported with exact denominators and **no pass line**, matching M3.6 ([evaluation-protocol.md](evaluation-protocol.md) §12).

### 0.3 Profiles and arithmetic in scope

Both still-image fingerprint extractors from `traceweave-image-fingerprint` are measured side by side over one shared decode stage:

1. **PDQ (256-bit DCT perceptual hash)** ([extraction-profile-image.md](extraction-profile-image.md) §4):
   - 256-bit hash (16 × 16-bit words, vendor hex order), 0–100 quality score, quality abstention `low-quality` at `quality <= 49`, 8 dihedral query variants (`orig`, `rot90`, `rot180`, `rot270`, `flipx`, `flipy`, `flipp`, `flipm`), catalogue stores `orig` only, query distance = minimum Hamming distance over the 8 query variants.
   - **IMGF.5 arithmetic baseline:** [IMGF.5](../reviews/imgf5-assessment-20261206.md) and its [independent recheck](../reviews/imgf5-recheck-20261206.md) established exact agreement (240/240 IMGF.2 vector hashes, 30/30 quality; 11,200/11,200 frozen synthetic hashes, 1,400/1,400 quality) on macOS arm64 across three independent implementations on identical decoded RGB: ThreatExchange C++ at `9f627fb1…` built with `-std=c++11 -O2 -fno-fast-math -ffp-contract=off`, Rust `tw-pdq`, and Go `pdq` (`3f8db38`). Those three differ by 2 bits on 4/10,482 compared hashes from the vendored ThreatExchange Python reference. **Decision D3 (§14.3)**, decided 2026-12-12 as option (a), pins the authoritative arithmetic for IMGF.6: contraction-off C++ / Rust `tw-pdq` / Go `pdq`, cross-checked byte-for-byte between Rust and Go.
2. **ISCC Content-Code Image v0 (64-bit DCT hash)** ([extraction-profile-image.md](extraction-profile-image.md) §5; [extraction-profile-image-draft3.md](extraction-profile-image-draft3.md)):
   - Pinned by **Decision D3 (§14.3)**, option (a), decided 2026-12-12: border trim (tolerant trim, tolerance 16, max 16 passes), exact integer greyscale `L = floor((19595*R + 38470*G + 7471*B + 32768) / 65536)`, exact IEEE-754 binary64 / fixed-point `2^22` bicubic resize to 32×32 (`traceweave-iscc-normalization-draft-1`, `draft-3` extraction config SHA-256 `38b2dc7c534cc93e321160a9bba1f885e0106f8212760559d0c744f4ddb8654d`), `iscc-core` 1.5.0 `soft_hash_image_v0` (64 bits, DC included), no quality abstention, 8 dihedral query variants on the 32×32 array, minimum Hamming distance over the 8 variants. The `draft-2` Pillow-13.0.0-defined normalization (D3 (b)) was not chosen.
   - **No combined verdict:** PDQ and ISCC are reported side by side. Distances are never added, multiplied, or combined into a joint score ([lane 08](../lanes/08-evidence-review.md), [extraction-profile-image.md](extraction-profile-image.md) §6).

### 0.4 External context (not our measurement) and what IMGF.6 does not claim

The [lane 10 report audit](../lanes/10-report-audit.md) and [e-img-f-2 §1a](image-experiment-protocol.md#1a-what-the-cited-benchmark-measured-not-our-measurement) cite Kazempourradi, Mojtahedi and Mohseni, *Watermarks and Fingerprints as Soft Bindings for Content Provenance* (`arXiv:2610.04151v1`, 2026-10-02, an author-run, unreplicated preprint): 267/26,820 (1.00% per query) PDQ false bindings against a 98,985-item product-heavy registry at a pair-level $10^{-7}$ threshold; 0% Recall@1 for PDQ on 70%-side crops, 15° rotation, and screenshot templates. **None of those figures is our measurement.**

Even if IMGF.6 closes `met`, this measurement does **not** establish:
- universal natural-image false-match rates outside the sampled permissive-licence corpus distribution and catalogue size $M$;
- adversarial evasion robustness (black-box PDQ evasion is documented as high in lane 10);
- authorship, ownership, copyright status, or provenance (fingerprints are finding aids over pixels; origin evidence requires a signed registration record);
- cross-host or cross-decoder equivalence unless a separate cross-host reproduction is run (§14.6).

---

## 1. Units and definitions

| Term | Exact definition |
| --- | --- |
| **Image artifact** | One eligible real image file (§3.3) in the acquired corpus. Identified in catalogues and records by an opaque ID (`img` + zero-padded decimal index) and its raw file `sha256` and `byteLength`. Local file paths and URLs are kept outside committed reports. |
| **Creator / source group** | One grouping key `group_id` representing one individual creator (photographer, artist or maker) in one source archive (§4.1). Every image belongs to exactly one group; no group spans two splits or both the catalogue and negative-query sets. |
| **Enrolled catalogue** | One canonical catalogue (`traceweave-image-catalogue-draft-1`) containing $M$ held-out (or tuning) original images from the catalogue groups, storing each entry's `orig` hash (for PDQ and ISCC) and abstention status. Entries that abstain for an extractor are recorded in the catalogue but not enrolled for that extractor. |
| **Negative query (the IMGF.6 unit)** | One eligible held-out real image from a **negative-query group** (disjoint from all catalogue groups and all tuning groups), searched against all enrolled entries of the held-out catalogue of size $M$ using all 8 dihedral query variants (up to $8 \times M$ hash comparisons per query). |
| **False alarm (per extractor)** | A negative query whose outcome is `match` or `ambiguous` — equivalently, `withinThresholdCount >= 1` (at least one enrolled catalogue entry has min-over-dihedral Hamming distance $\le T_{\text{ext}}$). Every such query counts toward $A_{\text{ext}}$, regardless of post-hoc audit label (§12a). |
| **Abstention** | Decode-stage abstention (`input-too-large`, `undecodable`, `unsupported-format`, `unsupported-bit-depth`, `multi-frame`, `too-many-pixels`, `unsupported-mode`, `too-small`) or extractor-stage abstention (PDQ `low-quality` at `quality <= 49`; ISCC has none). Decode abstentions are filtered at eligibility (§3.3) and bounded; PDQ `low-quality` abstentions on held-out negatives are bounded by a hard cap (§12, D5) so an extractor cannot meet the budget by abstaining. |
| **Positive query** | One deterministically transformed image derived from a held-out enrolled catalogue original (§6), searched against the full held-out enrolled catalogue of size $M$. |
| **Hit (positive query)** | Outcome is `match` AND the matched entry ID equals the true source original's ID. `ambiguous`, `no-match`, wrong-entry `match`, and `low-quality` / decode abstention are all misses, classified by their exact outcome code. |
| **Wrong-entry match on a positive** | Any positive query where at least one catalogue entry other than the true source is within threshold (`wrongWithinThresholdCount >= 1`), reported separately alongside recall. |

---

## 2. Order of work and freeze discipline

Each step is a commit (spec repository `[S]` or implementation repository `[I]`). No step starts before its prerequisites pass.

| Step | Content | Repo | Prerequisite / gate |
| --- | --- | --- | --- |
| 0 | Non-author review of this protocol draft; owner records decisions D1–D7 and rulings settle the open selection-rule choices (§14); **selection-rules digest** (§3–§4) filled in and committed. | S | Owner (D1–D7) |
| 1 | Candidate corpus manifest constructed from public metadata snapshots (no image bytes downloaded yet); stratum map committed before the list is generated (§3.4); licence & grouping verifier (`verify_image_manifest.py`) and its unit tests on synthetic metadata fixtures (§3.4) reviewed and passing; owner approves manifest & acquisition. | I / S | Step 0, Owner |
| 2 | **Acquisition (online, once):** download pinned image bytes into `TRACEWEAVE_EVAL_DIR/corpus/` (outside all git trees); verify per-file `sha256`, `byteLength`, and fail-closed licence metadata; run decode-only eligibility check (no perceptual hashes computed on held-out images). | I | Step 1; owner sign-off of the Step 1 list (§14.2); scheduling per D7 (§14.7) |
| 3 | **Grouping & split:** apply global (within-group and cross-group) exact-byte and exact-pixel deduplication before the per-group cap (§4.1); compute deterministic `splits.tsv` and commit its SHA-256 digest (`eval/imgf6/splits.tsv`). Stops, committing nothing, if either held-out partition has fewer than 2,000 images (§4.2). | I | Step 2 |
| 4 | **Timing & memory pilot (tuning split only):** run extraction, transformation generation, and search on the tuning split to verify runtime, peak RSS, and disk margins (§9). No held-out image is hashed or transformed. | I | Step 3 |
| 5 | **Harness rulings (if any):** resolve any implementation ambiguities found before tuning in a new draft that leaves the selection-rules digest unchanged; non-author review. | S | Step 4 |
| 6 | **Protocol freeze:** fill in the self-excluding **protocol digest** in this file and commit in `[S]`. That commit is pinned in `freeze.json` and checked for ancestry inside `[S]`, while `[I]` checks `splits.tsv` and `freeze.json` ancestry and immutability inside `[I]` (§8). | S | Steps 0–5 |
| 7 | **Tuning & threshold freeze (tuning split only):** evaluate the pre-declared threshold grid (§5) on tuning negatives and tuning positives; select $(T_{\text{pdq}}, T_{\text{iscc}})$ mechanically; commit `eval/imgf6/freeze.json` and `eval/imgf6/tuning-table.json`. | I | Step 6 |
| 8 | **Held-out run (offline):** under OS network denial (`sandbox-exec` deny-network or `scripts/offline`, probe failing first), extract held-out catalogue, held-out negatives, and deterministically generated held-out positives; run both Rust and Go PDQ bridges (exact parity check) and pinned ISCC extractor; produce canonical outputs. | I | Step 7 |
| 9 | **First held-out result commit:** commit `counts.json`, `searches.jsonl`, `positives.jsonl.gz`, `eligibility.json`, `identity.json`, and `resources.json` under `eval/imgf6/results/heldout/`. | I | Step 8 |
| 10 | **Independent reproduction:** a second person reruns from the frozen commit and pinned manifest on their own corpus root and confirms byte-identical counts and query records (§13). | I | Step 9 |
| 11 | **Verdict & post-verdict alarm audit:** run `imgf6-verdict` against the first held-out result commit (read via `git show`, clean tree); then perform the post-verdict alarm audit (§12a) and record the IMGF.6 outcome in `ROADMAP.md`. | S / I | Steps 9–10 |

**Held-out isolation rule:** Before Step 7 is committed, **no held-out image is hashed by PDQ or ISCC, no held-out transformation is generated, and no held-out distance is computed.** Step 2–3 may read held-out bytes solely to verify `sha256`, `byteLength`, decode eligibility (§3.3), and exact decoded-pixel SHA-256 for global exact-duplicate removal (§4.1).

---

## 3. Real-image corpus and licence criteria

> **Acquisition hold:** No real images are downloaded, cached, or inspected during protocol drafting. The owner decided the source (**D2 (§14.2)**: Option S1) and the scale (**D1 (§14.1)**: option A) on 2026-12-12. Explicit owner approval of the Step 1 list of image records is still required before any image bytes are fetched.

### 3.1 Licence allowlist (fail closed)

Every image in the corpus MUST carry a machine-verifiable, permissive licence that explicitly permits local storage, automated analysis, and creation of transformed derivatives (for §6) without non-commercial (`NC`), no-derivatives (`ND`), or copyleft share-alike (`SA`) restrictions on derived outputs:

| SPDX / standard identifier | Allowed | Rationale |
| --- | --- | --- |
| `CC0-1.0` | **Yes** | Public domain dedication; zero attribution or derivative ambiguity. |
| `PDM-1.0` (Public Domain Mark 1.0) / verified US-PD / pre-1929 PD | **Yes** (D2: Option S1) | Public domain works with machine-readable archive tag. |
| `CC-BY-4.0` / `CC-BY-3.0` / `CC-BY-2.0` | **No under Option S1 (D2)** | Permissive with attribution, but outside Option S1. Only the D2 fallback to Option S2 would admit `CC-BY-4.0`, and that fallback is a new selection-rules version with a new digest (§14.2). |
| `CC-BY-SA-*`, `CC-BY-NC-*`, `CC-BY-ND-*`, `All Rights Reserved`, custom/ambiguous licences, missing licence metadata | **No (rejected)** | Excluded to avoid share-alike, non-commercial, or no-derivatives constraints. |

**Fail-closed rule:** At acquisition (Step 2), the harness re-verifies each entry's licence identifier from the pinned source metadata snapshot. Any missing, altered, or non-allowlisted licence identifier aborts acquisition (exit 2); no image is silently admitted or skipped without a recorded walk verdict.

### 3.2 Sources (Option S1) and per-archive record rules

Option S1 draws from exactly three archives, and from nothing else (coordinator ruling as owner's delegate 2026-12-12, revised after non-author review and accepted the same day; [§14](#coordinator-rulings-on-the-step-0-choices-2026-12-12)). The rules below come from public documentation only, as read on 2026-12-12; no archive metadata was queried in writing them:

- **The Met:** the [Met Collection API documentation](https://metmuseum.github.io/) and the [Met Open Access README](https://github.com/metmuseum/openaccess). The API documentation records that the search endpoint `/public/collection/v1/search` was retired on 2026-10-01, so Step 1 enumerates Met objects through the object-ID listing `/public/collection/v1/objects` and the per-object records, never through search.
- **Smithsonian:** the [EDAN object record schema 1.09](https://sirismm.si.edu/siris/EDAN_IMM_OBJECT_RECORDS_1.09.pdf) and the Smithsonian Open Access README at revision [`c2ac3e2`](https://github.com/Smithsonian/OpenAccess/blob/c2ac3e2a671755e03e1ec439ad7b9b0020636281/README.md) (the source of the unit codes in §3.4). That repository is archived and points to the [AWS Open Data copy](https://registry.opendata.aws/smithsonian-open-access/), which Step 1 uses, pinned by snapshot date.
- **Wikimedia Commons:** the structured-data modelling pages for [authors](https://commons.wikimedia.org/wiki/Commons:Structured_data/Modeling/Author), [copyright](https://commons.wikimedia.org/wiki/Commons:Structured_data/Modeling/Copyright) and [depiction](https://commons.wikimedia.org/wiki/Commons:Structured_data/Modeling/Depiction); the Wikidata pages of the properties and items named below (P170, P275, P1001, P2093, P2699, P3831, P4174, P459, P518, P6216, P6243; Q30, Q4233718, Q6938433, Q19652, Q24238356, Q112134971); and the MediaWiki [imageinfo API](https://www.mediawiki.org/wiki/API:Imageinfo).

| `source` | Archive | One record, and its pinned ID | The record's images and their `imageIndex` | Licence → §3.1 identifier (anything else is rejected) | Creator field (§4.1) |
| --- | --- | --- | --- | --- | --- |
| `commons` | Wikimedia Commons | One file page: `pageid`, `revid` and the archive's `sha1` (imageinfo) | The file, `imageIndex` 0 | Structured data: `copyright license` (P275) = `Q6938433` (Creative Commons CC0 License) → `CC0-1.0`; otherwise `copyright status` (P6216) = `Q19652` (public domain) with an `applies to jurisdiction` (P1001) qualifier value `Q30` (United States of America) → `PDM-1.0` (verified US-PD) | The file's `creator` (P170) statement: an item value `Qn` gives the key `wd:Qn`; an unknown value ("somevalue") with qualifier `Wikimedia username` (P4174) gives `user:` followed by that username. Nothing else is a creator key: not the free-text author (`author name string`, P2093), not a URL (P2699), not the uploader |
| `met` | The Metropolitan Museum of Art Open Access | One object: `objectID` | `primaryImage` with `imageIndex` 0, and each URL in `additionalImages` with `imageIndex` equal to its 0-based array position plus 1 | `isPublicDomain` = `true` → `CC0-1.0`. The API documentation says the flag marks a public-domain artwork and that the API serves public-domain images; the Open Access README says works covered by the Met's Open Access policy are marked CC0 | `constituents[].constituentID` of the constituents whose `role` is exactly `Artist`, `Author`, `Designer`, `Maker` or `Photographer`. Constituents with any other role (for example a publisher, printer or manufacturer) are ignored and counted by role |
| `smithsonian` | Smithsonian Open Access | One object record: `record_ID` (the schema says it is permanent) | Each `online_media` `media` element of type `Images` whose `usage.access` is `CC0`; its `imageIndex` is its 0-based position in the record's `media` array, counting every element whatever its type | Record `metadata_usage.access` = `CC0` and the media element's `usage.access` = `CC0` → `CC0-1.0` | The text of each `freetext` entry of category `name` whose label is `Artist`, `Author`, `Creator`, `Maker` or `Photographer`. The public schema has no creator identifier, so this is a name string (§4.1) |

**Reading Commons structured data.** For each property, statements of deprecated rank are ignored; if any statement of the property has preferred rank, only the preferred ones are used, and otherwise the normal ones (the Wikibase "best rank" rule). The `applies to jurisdiction` condition holds if any of the statement's P1001 qualifier values is `Q30`.

Under these rules no S1 record is admitted under `CC-BY-*`, and `PDM-1.0` arises only from a Commons file recorded as public domain in the United States.

**When S1 falls back to S2 (fixed before any list exists).** As D2 decided, S2 opens only when S1 lacks variety. The verifier (§3.4) computes the variety test from metadata only, on the *projected corpus*: the Step 1 list's images split by §4.2 and then reduced by §4.1 step 3 (the catalogue sibling rule, then the per-group cap) in the §4.1 global order. Decode exclusions and exact deduplication need image bytes and are not projected.

- **Variety test:** each of the five strata other than `other` holds at least 5% of the projected corpus: $20 \cdot P_s \ge P$, where $P$ is the number of images in the projected corpus and $P_s$ the number in stratum $s$. `other` has no floor.
- **Size is not a fallback trigger.** The verifier also reports the projected held-out partition sizes $H_c$ and $H_n$, for information. If the real partitions come out under 2,000 after Step 3, the §4.2 partition shortfall rule applies. Whether S1 being too small should open a fallback is an open owner question (§14).

The list the test runs on is fixed by declarations made before it is generated. The Step 1 manifest declares each archive's enumeration route (the Met object-ID listing; the Smithsonian AWS snapshot at a pinned date; a pinned Commons query) and any bound on it, for example a cap on records per archive taken in ascending `SHA-256("traceweave-imgf6-list-v1\n" || source || ":" || sourceId)` order. A bounded list that fails the variety test is regenerated with a larger declared bound, or with none, before the owner judges the fallback. If the test passes, S1 is used and the fallback is not open. If it fails on an unbounded list, the owner judges at the sign-off of the list (D2, §14.2) whether to fall back to S2. Choosing S2 is a new selection-rules version: §3 is rewritten, the selection-rules digest is recomputed, and a non-author reviews the change before any download.

For reference, the options considered in draft 1 were S1 (CC0-only multi-archive, as above); S2 (Wikimedia Commons JPEG/PNG files with structured `CC0-1.0` or `CC-BY-4.0` licence templates, a non-empty uploader or author field and category tags, ordered by `SHA-256("traceweave-imgf6-select-v1\n" || source_id)`); and S3 (a fixed Open Images / YFCC100M metadata snapshot filtered to `CC0-1.0` / `CC-BY-2.0` rows with photographer IDs). **D2 (§14.2)** chose Option S1 on 2026-12-12. The exact pool query is frozen in the Step 1 manifest before any image bytes are fetched.

### 3.3 Per-entry manifest fields and eligibility rules

Each manifest entry MUST record:
- `id` (opaque sequential label, `img000001`…);
- `source` (archive identifier), `sourceId` (pinned object/page/revision ID), `imageIndex` (the image's index within its record, §3.2; 0 for a single-image record), `sourceUrl` (kept in private acquisition manifest; omitted from public result summaries);
- `licence` (exact allowlisted identifier) and `licenceMetaSha256`;
- `creatorKey` (the creator key from the §3.2 creator field, normalized as in §4.1 and used for grouping);
- `stratum` (coarse visual/subject category from a closed set: `natural-scene`, `architecture-urban`, `people-portrait`, `object-product`, `artwork-document`, `other`) and `stratumRule` (the §3.4 rule that set it, or `none`);
- `byteLength`, `sha256` (raw file bytes, verified at acquisition), and `format` (`JPEG` or `PNG`).

**Decode-stage eligibility rules** (matching [extraction-profile-image.md](extraction-profile-image.md) §3):
An acquired image is **eligible** if and only if:
1. File size $\le 67{,}108{,}864$ bytes (64 MiB);
2. `PIL.Image.open` + `load()` succeeds cleanly;
3. Signature-detected format is `JPEG` or `PNG` (WebP is not admitted: D4 (a));
4. PNG IHDR bit depth is 8 for colour types 0, 2, 4, 6 or 1/2/4/8 for colour type 3;
5. Single-frame only (animated PNGs/MPOs excluded as `multi-frame`);
6. Pixel count $W \times H \le 50{,}000{,}000$;
7. Mode is in `{L, LA, P, RGB, RGBA}` (CMYK, YCCK, YCbCr, 1-bit, PA, 16-bit excluded as `unsupported-mode`);
8. Oriented shorter side $\ge 32$ pixels.

**Exclusion bound:** Every excluded candidate is counted by reason code in `eligibility.json`. In the exclusion bound (`excluded * 20 > acquired_candidates`, §12), `excluded` counts **only decode rejections and Step 2 `decode-timeout` failures** (not §4.1 exact-duplicate removals, which are counted and reported separately in `eligibility.json`). If more than **5%** of acquired candidates (after format/size pre-filtering in the manifest) fail decode eligibility, `imgf6-verdict` exits 2 (error), preventing silent filtering of hard inputs.

### 3.4 Stratum mapping table

Each record's `stratum` comes from the table below (coordinator ruling as owner's delegate 2026-12-12, revised after non-author review and accepted the same day). All images of one record share its stratum.

**How the table reads.** Each row is one *clause*: a test of one field of the record.
- A clause matches if some value of the field matches some listed value, under the clause's match kind:
  - `exact`: the archive's string equals the listed value, case-sensitively.
  - `word`: some word of the field equals the listed value (Commons, defined below).
- A *rule* is all the rows that share a rule ID. It matches only if all its clauses match (AND).
- An alternative across fields is written as a separate rule with the same stratum, so the choice is an OR of consecutive rules (`met-4a`, `met-4b`).
- Within a source, rules are tried in table order. The first rule that matches sets `stratum` and `stratumRule`. A record that no rule matches is `other`, with `stratumRule` `none`; `other` is counted and reported like every stratum.
- In the `values` cell, values are separated by `;`.

**Commons words.** The `categories` field is the file page's categories that are not hidden (MediaWiki `prop=categories` with `clshow=!hidden`). Each category title loses its `Category:` prefix. It is then NFKC-normalized and lowercased by Unicode default full lowercasing (Python 3 `str.lower()`, not `casefold()`). Finally it is split into words, a word being a maximal run of characters whose Unicode general category is a letter (`L*`) or a number (`N*`). The lists hold plural forms only, so a category named in the singular (for example "Portrait of …") does not match and the file may land in `other` (§15).

| source | rule | clause | field | match | values | stratum |
| --- | --- | --- | --- | --- | --- | --- |
| `commons` | `commons-1` | `1` | `categories` | `word` | `paintings;drawings;prints;engravings;lithographs;illustrations;manuscripts;documents;maps;posters` | `artwork-document` |
| `commons` | `commons-2` | `1` | `categories` | `word` | `portraits;people;men;women;children;girls;boys;selfies` | `people-portrait` |
| `commons` | `commons-3` | `1` | `categories` | `word` | `architecture;buildings;churches;cathedrals;bridges;streets;skyscrapers;houses;castles;towers;cityscapes;skylines` | `architecture-urban` |
| `commons` | `commons-4` | `1` | `categories` | `word` | `landscapes;mountains;lakes;rivers;forests;beaches;waterfalls;sunsets;sunrises;clouds;coasts;valleys;deserts;glaciers` | `natural-scene` |
| `commons` | `commons-5` | `1` | `categories` | `word` | `products;tools;vehicles;cars;food;furniture;coins;bottles;toys;machines;clothing` | `object-product` |
| `met` | `met-1` | `1` | `department` | `exact` | `Photographs` | `people-portrait` |
| `met` | `met-1` | `2` | `tags[].term` | `exact` | `Portraits;Men;Women;Children;Girls;Boys` | `people-portrait` |
| `met` | `met-2` | `1` | `department` | `exact` | `Photographs` | `architecture-urban` |
| `met` | `met-2` | `2` | `tags[].term` | `exact` | `Architecture;Buildings;Cityscapes;Streets;Bridges;Churches` | `architecture-urban` |
| `met` | `met-3` | `1` | `department` | `exact` | `Photographs` | `natural-scene` |
| `met` | `met-3` | `2` | `tags[].term` | `exact` | `Landscapes;Mountains;Trees;Rivers;Lakes;Waterfalls;Seascapes` | `natural-scene` |
| `met` | `met-4a` | `1` | `classification` | `exact` | `Paintings;Drawings;Prints` | `artwork-document` |
| `met` | `met-4b` | `1` | `department` | `exact` | `European Paintings;Drawings and Prints;The Libraries` | `artwork-document` |
| `met` | `met-5` | `1` | `department` | `exact` | `American Decorative Arts;Ancient Near Eastern Art;Arms and Armor;Arts of Africa, Oceania, and the Americas;Egyptian Art;European Sculpture and Decorative Arts;Greek and Roman Art;Medieval Art;Musical Instruments;The Cloisters;The Costume Institute` | `object-product` |
| `smithsonian` | `smithsonian-1` | `1` | `unitCode` | `exact` | `NPG` | `people-portrait` |
| `smithsonian` | `smithsonian-2` | `1` | `unitCode` | `exact` | `SAAM;FSG;HMSG;NMAfA;AAA;SIL;FBR` | `artwork-document` |
| `smithsonian` | `smithsonian-3` | `1` | `unitCode` | `exact` | `CHNDM;NASM;NMAH;NPM;NMAI;NMAAHC;ACM;NMNHANTHRO;NMNHBIRDS;NMNHBOTANY;NMNHENTO;NMNHFISHES;NMNHHERPS;NMNHINV;NMNHMAMMALS;NMNHMINSCI;NMNHPALEO` | `object-product` |

**What falls to `other`:**
- **Met:** the departments `Asian Art`, `Islamic Art`, `Modern Art` and `The Robert Lehman Collection`, unless `met-1` to `met-4a` matches; and photographs without a listed tag.
- **Smithsonian:** the unit codes `NMNH`, `NMNHEDUCATION`, `HAC`, `NZP`, `SIA`, `NAA`, `EEPA`, `HSFA` and `CFCHFOLKLIFE`, and any code not listed. So Smithsonian records never fall in `architecture-urban` or `natural-scene`; those strata come from Commons and Met photographs.

**Committed copy.** The implementation repository commits the table as `eval/imgf6/stratum-map.tsv`:
- encoding UTF-8, with LF line endings;
- a header line `source`, `rule`, `clause`, `field`, `match`, `values`, `stratum`, separated by tabs;
- then one tab-separated line per table row, in table order, each cell being the row's cell text without its backticks.

**How the verifier reads it.** `verify_image_manifest.py` gets its reference copy from this protocol, not from code:
1. It reads this file from the spec commit pinned in the manifest (`git show`).
2. It checks that the file's §3–§4 bytes hash to the selection-rules digest in its header.
3. It finds the table's header line, which is exactly `| source | rule | clause | field | match | values | stratum |` and must occur exactly once as a whole line in §3–§4, and parses the table's rows: the lines after that header and the delimiter row, up to the first blank line.
4. It fails unless the TSV equals them line for line.

It then recomputes every record's `licence`, `creatorKey`, `imageIndex`, `stratum` and `stratumRule` from the record's pinned metadata, under §3.2, this section and §4.1. It reports:
- counts per source and stratum, and per rule;
- counts per listed value, so a value that matches nothing shows as zero;
- every distinct Met `department` and `classification` and every Smithsonian `unitCode` that no rule matched, with counts;
- the Met tag terms of records in `other`, with counts;
- the 100 most frequent words among Commons records in `other`;
- the Met constituent roles ignored under §3.2, with counts;
- rejections by reason;
- the variety test and the projected partition sizes.

**Frozen before the list is seen.** The TSV, with its SHA-256 recorded in the manifest, is committed before the Step 1 list is generated. After the list is seen, one kind of change is made, and it is mandatory, not optional and not chosen value by value: every listed value that the per-value counts show matches no record, and whose spelling in the archive can be identified, is replaced by the archive's own spelling of the same term. All such corrections go together into one new selection-rules version: the digest is recomputed, a non-author reviews it, the owner sees the variety test before and after, and the §3.2 S2 fallback is judged on the corrected version. No value or rule may be added, and no value may move to another stratum. From then on the TSV is in the §8 no-change check, and its SHA-256 is in the identity record. The §3.2 list of Met creator roles is under the same freeze: the verifier reports a count for each listed role, and after the list is seen the only change allowed is the same spelling correction, under the same conditions and in the same single version.

**Verifier tests.** At Step 1, the verifier is reviewed together with unit tests on synthetic metadata fixtures (no archive data) that cover:
- each licence branch, including rank handling;
- each rejection reason (§4.1);
- each stratum rule, including first-match order and `none`;
- each `imageIndex` rule;
- the normalization edge cases: NFKC, case, whitespace, empty keys and the placeholder prefixes.

---

## 4. Deterministic grouping, split, and stratified negatives

### 4.1 Photographer / source-level grouping (anti-leakage)

Real-image archives contain burst shots, bracketed exposures, crops of the same photograph, and visually near-identical studio shots from the same photographer or upload batch. Assigning individual images randomly would leak near-duplicates across tuning/held-out splits or between the enrolled catalogue and negative queries, artificially inflating false matches or overfitting thresholds.

Therefore:
1. **Group key:** `group_id = source + ":" + normalized_creator_key`, where `source` is `commons`, `met` or `smithsonian` (§3.2) and `normalized_creator_key` is the record's creator key from its §3.2 creator field (Commons `wd:Qn` or `user:` with the username; Met the decimal `constituentID`; Smithsonian the entry's text). The key is normalized by Unicode NFKC normalization, then Unicode default full lowercasing (Python 3 `str.lower()`), then stripping leading and trailing ASCII whitespace and collapsing internal ASCII whitespace runs to a single space (`0x20`). Grouping is by individual creator only (coordinator ruling as owner's delegate 2026-12-12, revised after non-author review and accepted the same day):
   - **No creator key: rejected.** A record without a creator key is rejected at manifest walk time as `missing-group-key`. That covers:
     - no creator field, or an empty key after normalization;
     - Commons: `creator` = no value; an item `Q4233718` (anonymous) or `Q24238356` (unknown); an unknown value without a Wikimedia username; or an unknown value qualified `object has role` (P3831) = `Q4233718` or `Q24238356`, even if it carries a username;
     - Met: no constituent with a §3.2 creator role;
     - Met or Smithsonian: a creator name (Met: the constituent's `name`) that, normalized, begins with `unknown`, `unidentified` or `anonymous`.

     There is no collection, department, accession or batch fallback.
   - **More than one creator: rejected.** A record with more than one distinct creator key is rejected as `multiple-creator-keys`. That means two Commons `creator` statements after the rank rule, two Met creator-role constituents with different IDs, or two Smithsonian creator-label entries that give different keys.
   - **One object, one group.** All images of one record (Met `primaryImage` and `additionalImages`; the Smithsonian record's media) share the record's group. A Commons file that reproduces a work is rejected as `reproduction-of-work`, so that copies of one work uploaded by different accounts do not form separate groups. A file counts as a reproduction if it has a `digital representation of` (P6243) statement, or if any of its statements is qualified `applies to part` (P518) = `Q112134971` (analog work), the form the Commons copyright modelling uses for a work with no Wikidata item.
   - **Counted.** The manifest counts each rejection reason per source, and the counts go to the owner with the Step 1 list. These rejections happen at manifest walk, before acquisition, and are not part of the §3.3 decode exclusion bound.
   - **Known limits.**
     - The Smithsonian key is a name string, because the public record schema has no creator identifier. Two spellings of one creator form two groups, and two creators sharing a name form one.
     - One Commons creator can appear both as `wd:Qn` and as `user:<name>`, forming two groups.
     - Lowercasing merges Wikimedia usernames that differ only in case. That is conservative: it can only merge groups.
     - Keys are not linked across sources, so one creator in two archives forms two groups.
     - Commons reproductions modelled neither way are not detected.

     Step 2 below removes verbatim copies across groups. Other near-copies across groups count as false alarms and are labelled after the verdict (§12a).
2. **Global exact deduplication (at Step 3, before hashing and before the per-group cap):**
   - Sort all decode-eligible acquired images globally by `SHA-256("traceweave-imgf6-global-order-v2\n" || group_id || "\n" || sourceId || "\n" || imageIndex)`, as lowercase hex, ascending. `imageIndex` is written in decimal ASCII without leading zeros, and the per-image index (coordinator ruling as owner's delegate 2026-12-12, revised after non-author review and accepted the same day) makes every image's key distinct. Ties, which only a hash collision could produce, are broken by `(group_id, sourceId)` in UTF-8 byte order, then by `imageIndex` numerically.
   - Visit images in that global order. If an image has the same raw-file `sha256` OR the same decoded-oriented RGB `pixelSha256` (`SHA-256("{W}x{H}x3:" || rgb_bytes)`) as any earlier surviving image — whether in the **same group** or a **different group** — drop it and record `within-group-duplicate` or `cross-group-duplicate` in `eligibility.json`. Removing within-group exact duplicates prevents identical catalogue entries from turning derived positive queries into `ambiguous` misses and prevents double-counting in held-out negatives.
   - Near-duplicates uploaded by *different* accounts are **not** filtered by PDQ/ISCC (filtering by the detector under test would bias the false-match rate); any such pair that collides in held-out testing counts as a false alarm and is labelled post-verdict in the alarm audit (§12a).
3. **Catalogue sibling rule, then per-group cap:** After global exact deduplication and the §4.2 split, which depends only on the surviving group IDs:
   - **(a) One view per record in a catalogue** (coordinator ruling as owner's delegate 2026-12-12, revised after non-author review and accepted the same day). In groups assigned to the tuning or held-out catalogue, only the first image of each record in the global order is kept. The record's other images are dropped and recorded as `catalogue-sibling-view` in `eligibility.json`.
     - Why: if several views of one object were enrolled, a positive derived from one view would match a sibling view. It would then be scored `ambiguous` or a wrong-entry `match`, which counts as a miss. Dropping the siblings keeps the §1 hit definition unchanged and avoids that bias in recall and tuning.
     - Negative-query groups keep all their views. A negative is never searched against views of its own record, because no negative group is a catalogue group.
   - **(b) Per-group cap.** So that no prolific creator dominates the corpus and no single group swings the verdict, each group then keeps at most **$K_{\max} = 5$** images: the first 5 in the global order of step 2.

### 4.2 Deterministic split assignment

Let $G$ be the number of groups with at least one image left after §4.1 step 2 (deduplication); the sibling rule and the cap of §4.1 step 3 remove no group. Sort all $G$ groups by `SHA-256("traceweave-imgf6-split-v1\n" || group_id)` as lowercase hex, ascending (0-indexed `0 .. G-1`), and partition them into four **strictly disjoint** sets with zero group overlap using exact integer cut indices `c1 = (15 * G) // 100`, `c2 = (30 * G) // 100`, and `c3 = (65 * G) // 100`:

| Partition | Index range (exact) | Role |
| --- | --- | --- |
| **Tuning catalogue** | `[0, c1)` (~15% of groups) | Enrolled originals for tuning threshold search (§5) |
| **Tuning negatives** | `[c1, c2)` (~15% of groups) | Unrelated negative queries for tuning (§5) |
| **Held-out catalogue** | `[c2, c3)` (~35% of groups; target $M$ images) | Enrolled originals for IMGF.6 measurement and §6 positives |
| **Held-out negatives** | `[c3, G)` (~35% of groups; target $N$ images) | Unrelated negative queries for the IMGF.6 verdict (§12) |

Exact target counts $(M, N)$ are tied to the owner-chosen false-alarm budget in **D1 (§14.1)** (option A, decided 2026-12-12: **$M = 2{,}000$** held-out enrolled catalogue images and **$N = 2{,}000$** held-out unrelated negative queries, with tuning split scaled proportionally at $M_{\text{tune}} \approx 850$, $N_{\text{tune}} \approx 850$). The Step 1 candidate pool MUST be sized so that, after the 5% decode-exclusion allowance (§3.3), the §4.1 deduplication and the per-group cap, the held-out catalogue partition holds at least $M = 2{,}000$ images and the held-out negatives partition at least $N = 2{,}000$; the manifest records the pool size and the reasoning for it. `eval/imgf6/splits.tsv` records `(image_id, group_id, partition, stratum)` and its SHA-256 digest is committed at Step 3.

**Partition shortfall (coordinator ruling as owner's delegate 2026-12-12, revised after non-author review and accepted the same day).** If, after Step 3, the held-out catalogue partition holds fewer than 2,000 images or the held-out negatives partition fewer than 2,000, Step 3 stops: `splits.tsv` is not committed, no image is hashed, and the work returns to Step 1 for a larger list, which needs the owner's sign-off again. A larger list changes the manifest, not these rules, so the selection-rules digest stands. `imgf6-verdict` checks the two counts again (§12). This is the choice consistent with §12, which turns every failed precondition into `error` with no verdict rather than a weaker verdict. The realised-$N$ rule of D1 absorbs PDQ `low-quality` refusals within their 5% cap; it is not meant for an undersized partition, and the operating characteristics the owner accepted with D1 (§14.1) are computed at $N = 2{,}000$. Stopping costs nothing in held-out isolation, because at Step 3 no held-out image has been hashed.

### 4.3 Stratified negative queries

Every held-out negative query is evaluated against the entire held-out enrolled catalogue of size $M$. In addition to the overall held-out false-alarm count $A / N$, the report breaks down false alarms across four pre-declared views, each with its explicit denominator:

1. **Per-stratum alarm counts:** for each closed `stratum` $s$ (§3.3), alarming queries in stratum $s$ divided by $N_s$ (eligible held-out negative queries in stratum $s$, where $\sum_s N_s = N$).
2. **Same-category vs cross-category alarming queries:** (a) queries matching at least one catalogue entry in the **same** `stratum` (hard negatives, e.g., two unrelated `architecture-urban` or `object-product` photographs from different photographers) divided by $N$; and (b) queries matching at least one catalogue entry in a **different** `stratum` divided by $N$. Because a single alarming query may match entries in both same and different strata, these two counts can overlap (while `no-match` queries appear in neither).
3. **Near-floor quality / low-texture boundary:** alarming queries with PDQ quality in `[50, 69]` (just above the `quality <= 49` abstention floor) divided by $N_{\text{low-q}}$ (all eligible held-out negative queries with PDQ quality in `[50, 69]`), reported separately to expose whether low-texture real images drive false collisions in PDQ or ISCC.
4. **Negative-control synthetic/degenerate set (§6.2):** reported strictly outside $A / N$ as a separate sanity/boundary table.

The primary IMGF.6 verdict (§12) always uses the full unstratified held-out negative count $A / N$; stratification is diagnostic and never excludes any alarm.

---

## 5. Tuning and threshold selection

Threshold calibration runs **exclusively on the tuning split** (Steps 6–7), after the protocol digest is frozen and before any held-out image is hashed.

### 5.1 Pre-declared threshold grids

- **PDQ threshold grid ($T_{\text{pdq}}$):** integers `15, 19, 23, 27, 31, 35, 39, 43, 47` (spanning tighter-than-vendor through relaxed values; `31` is the vendor starting recommendation). Quality abstention floor remains fixed at `quality <= 49` (profile §4.9).
- **ISCC Image-Code threshold grid ($T_{\text{iscc}}$):** integers `1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12` (`7` is the `e-img-f-2` experimental value).

### 5.2 Deterministic selection rule

For each extractor independently:
1. Evaluate all tuning negative queries ($N_{\text{tune}}$) against the tuning catalogue ($M_{\text{tune}}$) across every candidate threshold $T$ in the grid (distances are computed once and thresholded for each $T$).
2. Admit only thresholds $T$ whose tuning false-alarm count satisfies the catalogue-size-scaled tuning budget:
   $$A_{\text{tune}}(T) \times q \times M_{\text{target}} \le N_{\text{tune}} \times p \times M_{\text{tune}}$$
   (exact integer arithmetic, where $p / q$ and $M_{\text{target}}$ are the owner-selected budget and held-out catalogue target from D1, and $M_{\text{tune}}$ is the enrolled tuning catalogue count for that extractor). Scaling by $M_{\text{target}} / M_{\text{tune}}$ ($\approx 2.33\times$ under the 15%/35% split) accounts for the approximately linear growth of per-query false-match rate with catalogue size (§15), preventing a threshold from passing on the smaller tuning catalogue only to exceed $p / q$ on the held-out catalogue.
3. Among admitted thresholds, select the $T$ that maximizes macro-averaged recall across the 12 core non-adversarial transformation rungs (`jpeg90`, `jpeg75`, `jpeg50`, `jpeg30`, `resize50`, `resize25`, `crop90`, `brightness+15`, `contrast+20`, `flip-h`, `rot90`, `overlay-corner`) on a deterministic stratified subset of $P_{\text{tune}} = \min(200, M_{\text{tune,eligible}})$ eligible tuning catalogue originals (drawn before PDQ `low-quality` filtering using the exact largest-remainder allocation of §6.1 with within-stratum sort key `SHA-256("traceweave-imgf6-tune-pos-v1\n" || image_id)` ascending).
4. **Tie-breaker:** smallest $T$ (strictest threshold).
5. **Fallback if no $T$ meets the tuning budget:** select the smallest $T$ in the grid (strictest threshold) and record `tuningFallback: true` in `freeze.json`. The protocol still proceeds to held-out evaluation and computes the honest verdict (which may be `negative-result`).

The full tuning table (`tuning-table.json`, listing $A_{\text{tune}}$, $N_{\text{tune}}$, abstentions, and per-rung recall for every $T$) is committed together with `freeze.json` at Step 7.

---

## 6. Transformation ladder and controls

### 6.1 Positive transformation ladder

Applied to a deterministic stratified subset of **$P = \min(500, M_{\text{eligible}})$** **eligible** held-out catalogue originals (drawn *before* PDQ `low-quality` filtering, so PDQ and ISCC are evaluated on the exact same $P$ images). Stratum counts use exact integer largest-remainder allocation: for each stratum $s$ with $M_s$ eligible held-out catalogue originals ($M_{\text{eligible}} = \sum_s M_s$), assign $\lfloor (P \cdot M_s) / M_{\text{eligible}} \rfloor$ slots, then distribute the remaining $P - \sum_s \lfloor (P \cdot M_s) / M_{\text{eligible}} \rfloor$ slots one each in descending order of `(P * M_s) mod M_eligible` (ties broken by stratum name in ASCII order). Within each stratum $s$, select the first $n_s$ images sorted by `SHA-256("traceweave-imgf6-pos-v1\n" || image_id)` ascending.

**Input & encoder rules:** Every transform operates on the **post-§3.3 decoded, EXIF-oriented, alpha-flattened `H×W×3` `uint8` RGB array** (never raw file bytes, so `RGBA`/`L`/`P` PNGs and EXIF-rotated JPEGs are handled uniformly). Each transformed output is encoded to file bytes by pinned Pillow/libjpeg-turbo/codec versions with no EXIF, ICC, or text metadata, then passed through the full profile decode stage (§3.3) before extraction. All PNG outputs use `compress_level=6, optimize=False` unless noted; all `Image.resize` calls pass `reducing_gap=None`.

| Family | Rung ID | Exact deterministic definition | Output format |
| --- | --- | --- | --- |
| **Lossless / format** | `png-rt` | Lossless PNG re-encode (`compress_level=1`, `optimize=False`) | PNG |
| **Lossless / format** | `format-convert` | Cross-format conversion: JPEG originals → PNG (`compress_level=6, optimize=False`); PNG originals → baseline JPEG (`quality=95, subsampling=2, optimize=False, progressive=False`). Reported as one rung (denominator $P$) and broken out by source format as `jpeg-to-png` ($P_{\text{jpeg}}$) and `png-to-jpeg95` ($P_{\text{png}}$), where $P_{\text{jpeg}} + P_{\text{png}} = P$. | PNG / JPEG |
| **Format (WebP)** | `webp-q80-to-png` | Encode to lossy WebP (`quality=80`, `method=4`, pinned libwebp), then decode and re-encode as PNG (`compress_level=6, optimize=False`) to isolate WebP compression distortion under `draft-3` JPEG/PNG decode. *(Native WebP input is tested only as the §6.2 decode-rejection control, D4 (a).)* | PNG |
| **JPEG quality ladder** | `jpeg90`, `jpeg75`, `jpeg50`, `jpeg30` (4 rungs) | Baseline JPEG: `quality=q`, `subsampling=2` (4:2:0), `optimize=False`, `progressive=False` | JPEG |
| **Resize / downscale** | `downscale50`, `downscale25` (2 rungs) | Direct downscale to `(max(32, W//2), max(32, H//2))` and `(max(32, W//4), max(32, H//4))` with `LANCZOS`, `reducing_gap=None` | PNG |
| **Resize round-trip** | `resize50`, `resize25` (2 rungs) | Downscale to `(max(32, W//2), max(32, H//2))` / `(max(32, W//4), max(32, H//4))` with `LANCZOS`, then upscale back to `(W, H)` with `BICUBIC`, both `reducing_gap=None` (matching `e-img-f-2`) | PNG |
| **Mild & deep crop** | `crop95`, `crop90`, `crop75`, `crop50` (4 rungs) | Centre crop keeping area fraction $a \in \{0.95, 0.90, 0.75, 0.50\}$: side factor $s = \sqrt{a}$, `cw = max(32, floor(W*s + 0.5))`, `ch = max(32, floor(H*s + 0.5))`, centred (`left = floor((W - cw)/2)`, `top = floor((H - ch)/2)`). | PNG |
| **Photometric** | `brightness+15`, `brightness-15` (2 rungs) | Per-channel exact integer scale: `clip(floor((c * 115 + 50) / 100), 0, 255)` and `clip(floor((c * 85 + 50) / 100), 0, 255)` | PNG |
| **Photometric** | `contrast+20`, `contrast-20` (2 rungs) | Per-channel exact integer contrast around 128: `clip(floor(((c - 128) * 120 + 50) / 100) + 128, 0, 255)` and `... * 80 ...` | PNG |
| **Dihedral geometry** | `flip-h`, `rot90`, `rot180` (3 rungs) | Exact `Image.Transpose.FLIP_LEFT_RIGHT`, `Image.Transpose.ROTATE_90`, and `Image.Transpose.ROTATE_180` (not `Image.rotate`; tests 8-variant dihedral search) | PNG |
| **Non-dihedral rotation** | `rot5`, `rot15` (2 rungs) | Counter-clockwise rotation by 5° and 15° (`Image.rotate(..., resample=BICUBIC, expand=False, fillcolor=(128, 128, 128))`) — known-limit stress rungs | PNG |
| **Watermark / overlay** | `overlay-corner` | Deterministic opaque rectangle in bottom-right corner (`bw = max(5, floor(W * 0.25))`, `bh = max(5, floor(H * 0.20))`, ~5% area), solid RGB `(235, 235, 235)` with an **inner** 2 px dark border `(30, 30, 30)` | PNG |
| **Watermark / overlay** | `overlay-banner` | Semi-transparent horizontal band centred vertically (`bh = max(1, floor(H * 0.12))`, `top = floor((H - bh) / 2)`), full width, blended at exact integer alpha 30% (`out = (c * 70 + 255 * 30 + 50) // 100`) | PNG |
| **Screenshot border** | `screenshot-sim` | Paste onto `(W+80)x(H+80)` RGB `(240, 240, 240)` canvas at `(40, 40)`, then `BICUBIC` resize (`reducing_gap=None`) to `((8*(W+80)+5)//10, (8*(H+80)+5)//10)` (matching `e-img-f-2`) | PNG |

Total positive queries across all **27** rungs: $P \times 27 = 13{,}500$ (at $P = 500$), each searched against the full $M$-entry held-out catalogue. Every rung reports hit count, wrong-top match, ambiguous, no-match, abstentions by code, wrong-entry-within-threshold count, and full distance histogram, all with exact denominator $P$ (plus $P_{\text{jpeg}}$ and $P_{\text{png}}$ sub-rows for `format-convert`).

### 6.2 Negative controls and adversarial / boundary fixtures

Reported in a separate control table (never mixed into the held-out negative verdict denominator $N$):

1. **Degenerate / low-texture controls (20 synthetic fixtures):** solid colour fills (black, white, mid-grey, RGB primaries), smooth single-axis gradients, and low-contrast noise. Verifies that PDQ abstains `low-quality` (quality $\le 49$) while recording whether ISCC (which has no quality floor) collides with any enrolled natural image.
2. **Decode-boundary rejection controls (10 fixtures):** (1) 16-bit PNG (`unsupported-bit-depth`), (2) 2-bit grey PNG (`unsupported-bit-depth`), (3) CMYK JPEG (`unsupported-mode`), (4) YCCK JPEG (`unsupported-mode`), (5) animated multi-frame PNG (`multi-frame`), (6) truncated JPEG (`undecodable`), (7) 16×16 PNG (`too-small`), (8) >50,000,000-pixel PNG (`too-many-pixels`), (9) >64 MiB input (`input-too-large`), and (10) native WebP (`unsupported-format` under `draft-3`). Verifies every decode abstention code fires cleanly.
3. **Adversarial / known-evasion positive controls (50 held-out originals):** combined `rot15` + `crop50` + `overlay-banner` — confirms the harness records misses honestly rather than leaking IDs or overfitting.

---

## 7. Implementation parity and determinism checks

Before and during the held-out run (Step 8), the harness enforces:

1. **Fresh reference-vector check (IMGF.2):** re-runs `check_vectors.py` against the 30 pinned `pdq/data` vectors and `iscc-core` 1.5.0 conformance vectors before hashing any corpus image; requires clean tree afterward.
2. **PDQ two-implementation exact parity (IMGF.5):** every held-out catalogue entry and every held-out negative query (and a deterministic 1-in-20 sample of positive queries, plus 100% of any positive query that hits or abstains) is hashed on identical decoded RGB frames by **both** stamped Rust `tw-pdq` and stamped Go `pdq` binaries built from the pinned implementation commit. Any single-bit hash or quality divergence is a fatal error (exit 2, no verdict).
3. **ISCC exact normalization check:** under D3 (a) (decided 2026-12-12), uses the `draft-3` explicit integer/binary64 normalization (`traceweave-iscc-normalization-draft-1`, checked against the 15+1 `draft-3` fixtures before the run starts).
4. **Offline execution proof:** Steps 7–8 run under OS network denial (`sandbox-exec` deny-network on macOS, or `scripts/offline` on Linux), with the loopback bind/connect probe (`127.0.0.1:0` and `127.0.0.1:1`) confirmed refused with `EPERM`/`EACCES` before any image is read.
5. **Determinism check:** two independent processes on a 100-image held-out smoke check (or full rerun at Step 10) must produce byte-identical `counts.json`, `searches.jsonl`, decompressed `positives.jsonl.gz`, and private `catalogue.json` outputs (§10).

---

## 8. Freeze, ancestry, and identity record

Matching [evaluation-protocol.md](evaluation-protocol.md) §8, ancestry checks are scoped within each repository's own commit graph:

1. **Ancestry and immutability:**
   - **In `[S]` (`traceweave-spec`):** `git merge-base --is-ancestor "$PROTO_FREEZE" "$SPEC_COMMIT"` exits 0 (where `$PROTO_FREEZE` is the Step 6 protocol freeze commit and `$SPEC_COMMIT` is the spec commit recorded in `freeze.json`), and `research/drafts/image-evaluation-protocol.md` at `$SPEC_COMMIT` hashes to the exact self-excluding protocol digest recorded in `freeze.json`.
   - **In `[I]` (`traceweave`):** `git merge-base --is-ancestor "$SPLIT" "$FIRST"` and `git merge-base --is-ancestor "$FREEZE" "$FIRST"` both exit 0 (where `$SPLIT` is the Step 3 split commit, `$FREEZE` is the Step 7 freeze commit, and `$FIRST` is the Step 9 first held-out result commit), AND `git diff --quiet "$FREEZE" "$FIRST" -- eval/imgf6/freeze.json eval/imgf6/splits.tsv eval/imgf6/manifest.json eval/imgf6/acquisition.json eval/imgf6/stratum-map.tsv` exits 0 so frozen artifacts cannot be altered between freeze and the first held-out result commit.
2. **Clean tree:** the harness refuses to run tuning or held-out evaluation if `git status --porcelain --untracked-files=all` is non-empty.
3. **Identity record (`eval/imgf6/results/heldout/identity.json`):** records spec commit, implementation commit, protocol version (the version in force at the Step 6 freeze), selection-rules digest, self-excluding protocol digest, extraction and matching config digests, corpus root path (redacted to placeholder in committed public summaries), manifest SHA-256, `stratum-map.tsv` SHA-256, `splits.tsv` SHA-256, `freeze.json` SHA-256, Rust/Go/Python/Pillow/libjpeg-turbo/iscc-core versions, network probe result, and `crossHost: not-tested` (unless a second platform is run).

---

## 9. Resource budget and abort rules

All CPU work runs sequentially under `nice -n 19` with no GPU. Exact figures are calibrated on the tuning split at Step 4 before freezing.

| Resource | Preliminary estimate (at $M=2{,}000, N=2{,}000, P=500$) | Abort / enforcement rule |
| --- | --- | --- |
| **Corpus disk** | ~2–8 GB raw real images (assuming 0.5–1.5 MB average JPEG/PNG across ~5,700 total images across tuning + held-out) | Refuses to start if free disk on `TRACEWEAVE_EVAL_DIR` volume is below **20 GB** default (**10 GB** hard minimum); aborts mid-run (exit 2) if free disk drops below margin. |
| **Derived outputs** | ~50–200 MB canonical catalogues, query JSONL (deterministic gzip), and summaries | Transformed positive images are generated in memory or temporary files deleted immediately after extraction; never persisted to git. |
| **Extraction count** | **17,500** held-out extractions ($2{,}000$ catalogue + $2{,}000$ negatives + $13{,}500$ positives across 27 rungs), plus 80 control fixtures (§6.2); ~1,700 tuning catalogue+negatives + 2,400 tuning positives (200 × 12 core rungs) | Per-image decode + hash timeout: **30 s**. During Step 2 eligibility, a timed-out image is recorded as `decode-timeout` and counted against the 5% eligibility bound (§3.3). During Step 8 (after eligibility and `splits.tsv` are frozen), any 30 s per-image timeout is a **fatal error (exit 2, no verdict)** rather than mutating `eligibility.json`. |
| **Wall clock** | ~20–70 min for held-out run (dominated by Pillow decode + transformation encoding; Rust/Go PDQ and bitwise Hamming search over $M=2{,}000$ take <1 ms/query) | Hard wall-clock abort at **4 hours** per phase (tuning or held-out). Aborted run writes `status: aborted-time-limit` with no counts and **exits 2** (never colliding with `negative-result` exit 3). |
| **Peak memory (RSS)** | < 1.5 GB (streaming extraction, in-memory catalogue hashes < 1 MB) | Memory watchdog kills and aborts (exit 2, no verdict) if process tree exceeds **75%** of host RAM (or 8 GB hard cap, whichever is lower). |

Two consecutive aborts pause execution and require an owner decision; an aborted run is never a verdict.

---

## 10. Recorded outputs and metrics

Committed under `eval/imgf6/results/heldout/` (never containing raw image bytes, pixels, or local absolute paths; the private `catalogue.json` stays under `TRACEWEAVE_EVAL_DIR/derived/` and is compared byte-for-byte during §13 reproduction):

- `counts.json`: canonical JSON (sorted keys, no whitespace, integers only) holding every count and denominator for PDQ and ISCC separately:
  - Eligibility counts per partition and rejection reason;
  - Catalogue enrollment counts and PDQ `low-quality` abstentions;
  - Held-out negative query outcomes (`match`, `ambiguous`, `no-match`, `low-quality`, decode errors), total alarms $A_{\text{ext}}$, denominator $N_{\text{ext}}$, and per-stratum breakdowns;
  - Per-rung positive outcomes (hit, wrong-top, ambiguous, no-match, abstentions, wrong-entry-within-threshold) with denominator $P$;
  - Control-table counts (§6.2);
  - Distance histograms (nearest-entry distance on held-out negatives; true-source and nearest-wrong distance per positive rung) so counts can be re-inspected at any threshold without re-running;
  - Cross-implementation parity counts (must be 0 divergences).
- `searches.jsonl`: one canonical JSON line per held-out negative query (opaque query ID, group ID, stratum, PDQ quality, outcome, nearest distance, full `withinThreshold` list of `[entry_id, distance]` pairs without truncation, `withinThresholdCount`).
- `positives.jsonl.gz`: deterministic gzip (mtime 0, no filename) of one canonical JSON line per positive query; reproduction compares decompressed bytes.
- `eligibility.json`, `identity.json`, `resources.json` (wall time and peak RSS kept separate from deterministic files).

---

## 11. Statistical bounds and dependence

Negative queries within the same `group_id` (up to $K_{\max} = 5$ images per photographer) and queries sharing the same enrolled catalogue of size $M$ are not fully independent. Therefore, alongside the point estimate $A / N$, the report MUST print:

1. **Exact Clopper–Pearson 95% interval** (two-sided) and one-sided 95% upper bound on $A / N$, explicitly labelled *"assumes independence, which does not hold across shared catalogue entries or within-group images"*;
2. **Group-level false-alarm count:** number of distinct negative-query groups having at least one false alarm, divided by total negative-query groups $G_{\text{neg}}$;
3. **Leave-one-group-out range** of $A / N$ (dropping each negative-query group and each catalogue group in turn) to expose whether a single prolific or anomalous source drives the rate;
4. **Catalogue-hit concentration:** number of distinct enrolled catalogue entries responsible for the $A$ false alarms (exposing "hub" images).

**Exact one-sided 95% Clopper–Pearson upper bounds at 0 observed alarms ($1 - 0.05^{1/N}$, assuming independence):**

| Held-out negative queries $N$ | 500 | 1,000 | 2,000 | 5,000 | 10,000 |
| --- | --- | --- | --- | --- | --- |
| Upper bound at $A = 0$ | 0.00597 | 0.00299 | 0.00150 | 0.00060 | 0.00030 |

---

## 12. Exact verdict computation (`imgf6-verdict`)

Inputs: `searches.jsonl`, `counts.json`, `eligibility.json`, and `identity.json` read directly from the **first held-out result commit** via `git show` (refusing a dirty working tree, exit 2), together with `freeze.json` (whose rational budget $p / q$ must equal the owner decision in §14.1).

1. **Re-derive, do not trust summary:** recompute $A_{\text{ext}}$, $N_{\text{ext}}$, $M_{\text{enrolled,ext}}$, held-out catalogue PDQ `low-quality` abstentions $L_{\text{cat,pdq}}$, and held-out negative PDQ `low-quality` abstentions $L_{\text{neg,pdq}}$ directly from `searches.jsonl` and catalogue summary records, and recompute the decode exclusion rate from `eligibility.json`. Any mismatch against `counts.json` exits 2.
2. **Error conditions (exit 2, no verdict):**
   - $N_{\text{ext}} = 0$ or $M_{\text{enrolled,ext}} = 0$;
   - held-out catalogue partition `M_total_cat < 2000` or held-out negatives partition `N_total_neg < 2000` (§4.2 partition shortfall; Step 3 already stops on it, so this is a recheck);
   - failed repo-scoped ancestry, immutability, freeze-digest, or code-identity check (§8);
   - Step 2 decode exclusion rate $> 5\%$ (`excluded * 20 > acquired_candidates`, where `excluded` covers decode rejections and Step 2 `decode-timeout` only, excluding §4.1 deduplication removals);
   - any Step 8 per-image timeout (§9);
   - PDQ `low-quality` abstention rate $> 5\%$ on held-out negatives (`L_neg_pdq * 20 > N_total_neg`) OR $> 5\%$ on the held-out catalogue (`L_cat_pdq * 20 > M_total_cat`, symmetric cap preventing silent catalogue shrinkage; D5 (a));
   - any Rust/Go PDQ parity divergence ($> 0$) or reference-vector failure;
   - aborted run status.
3. **Exact integer decision rule (computed separately for `pdq` and `iscc`):**
   - **`met`** (exit 0) iff $A_{\text{ext}} \times q \le N_{\text{ext}} \times p$ (where $N_{\text{ext}}$ is all eligible non-abstaining held-out negative queries, and abstentions are bounded by the 5% caps above: D5 (a), decided 2026-12-12; strict inclusion, D5 (b), was not chosen);
   - **`negative-result`** (exit 3) iff $A_{\text{ext}} \times q > N_{\text{ext}} \times p$.
   - Every rendering of the verdict MUST report $M_{\text{enrolled,ext}}$ beside $M_{\text{total,cat}}$ for each extractor.
4. **Invocation and exit-code precedence:**
   - Single-extractor mode (`imgf6-verdict --extractor pdq|iscc`): prints that extractor's verdict JSON and exits `0` (`met`), `3` (`negative-result`), or `2` (`error`).
   - Combined mode (`imgf6-verdict`, default): prints both independent per-extractor verdicts in canonical JSON (`{"pdq": ..., "iscc": ...}`) and exits by strict precedence: **any `error` → exit `2`; else both `met` → exit `0`; else any `negative-result` → exit `3`**. Combined exit status never merges the two extractors' metrics or verdicts.
5. **No recall floor:** §6 positive recall is printed beside the verdict without altering exit status.

---

## 12a. Post-verdict alarm audit (never changes the verdict)

After `imgf6-verdict` prints its verdict, every held-out negative false alarm (up to 50 alarms; if $> 50$, a deterministic sample of 50 selected by lowest `SHA-256("traceweave-imgf6-audit-v1\n" || query_id)`) is inspected by a named non-author labeller (assigned in `freeze.json`) using only the query image and matched catalogue image, and assigned exactly one label:

- `unintended-near-duplicate`: same underlying photograph/artwork (e.g., re-uploaded crop/edit under a different account);
- `same-scene-different-creator`: distinct photographs of the same landmark, object, or template;
- `degenerate-low-texture`: flat, dark, overexposed, or minimal-detail images colliding due to low entropy;
- `accidental-collision`: visually unrelated images colliding within threshold.

Labels are committed to `eval/imgf6/results/heldout/alarm-audit.jsonl` and **never** alter $A$, $N$, or the IMGF.6 verdict.

---

## 13. Independent reproduction

A second person, on their own machine:
1. Clones the implementation repository at the first held-out result commit and runs the §8 ancestry and digest checks (exit 0).
2. Re-acquires the corpus from the pinned Step 1 manifest into their own `TRACEWEAVE_EVAL_DIR`, verifying every file's `sha256`, `byteLength`, and fail-closed licence metadata (exit 0).
3. Rebuilds `splits.tsv` and confirms its SHA-256 equals Step 3's committed digest.
4. Reruns Step 8 under OS network denial using the frozen thresholds in `freeze.json` (tuning need not be rerun).
5. Confirms byte-identical `counts.json`, `searches.jsonl`, and decompressed `positives.jsonl.gz` (`cmp`, exit 0).
6. Compares `resources.json` against the original run (on matching OS and architecture: wall-time ratio in `[0.5, 2.0]` and peak RSS ratio in `[0.8, 1.25]`; on a different OS/arch, recorded without pass/fail).

---

## 14. Owner decisions

The owner decided D1–D7 on 2026-12-12 (below). The coordinator, as the owner's delegate and within those decisions, ruled on the open selection-rule choices the same day; after a non-author review the rulings were revised and the coordinator accepted them. Nothing in this protocol is frozen yet, and **no real images may be downloaded** until the owner also signs off the Step 1 list of image records (§2, §14.2).

### Decisions recorded, 2026-12-12

On 2026-12-12 the owner accepted every recommendation of the IMGF.6 decision packet for D1–D7, as relayed by the coordinator. The packet put the questions in plain words, each with its recommendation; the options and the author's recommendations of draft 1 are kept below each decision as history.

| Decision | Chosen | Where it applies |
| --- | --- | --- |
| D1 | Option **A**: budget $p / q$ = `1/100` per query; $M = 2{,}000$ held-out catalogue images and $N = 2{,}000$ held-out negative queries. `met` iff $100 \cdot A \le N$, where $N$ is the realised count of eligible held-out negative queries and, for PDQ, excludes `low-quality` refusals (D5 (a)); at $N = 2{,}000$ that is $A \le 20$ | §4.2, §5.2, §12 |
| D2 | Option **S1** (CC0 and public-domain only: Wikimedia Commons CC0, Smithsonian Open Access, Met Open Access), falling back to **S2** only if S1 lacks variety. Storage root `TRACEWEAVE_EVAL_DIR` = `~/traceweave-eval-imgf6`, outside every repository, never synced. The second sign-off, on the list of image records before any download, stands | §3.1, §3.2, §3.3 |
| D3 | PDQ **(a)**: contraction-off C++ / Rust `tw-pdq` / Go `pdq`. ISCC **(a)**: `draft-3` explicit integer/binary64 normalization (`traceweave-iscc-normalization-draft-1`) | §0.3, §7 |
| D4 | The §6.1 ladder bounds confirmed (JPEG down to `q=30`, downscale to 25%, crop to 50% area, brightness ±15%, contrast ±20%, rotations 5° and 15°, corner and banner overlays). WebP **(a)**: no new profile; native WebP tested only as a §6.2 rejection control, plus `webp-q80-to-png` | §3.3, §6.1, §6.2 |
| D5 | Separate verdicts for PDQ and ISCC, no combined score. PDQ `low-quality` **(a)**: left out of $N_{\text{pdq}}$ and $M_{\text{enrolled,pdq}}$, error (exit 2) above either 5% cap, counts reported beside the verdict | §0.2, §12 |
| D6 | **Single host** (this macOS arm64 machine), `crossHost: not-tested` recorded, Linux as a later follow-up. The independent reproducer (§13) and the alarm-audit labeller (§12a) are **not yet named**; the owner names both before the freeze | §8, §12a, §13 |
| D7 | Confirmed: IMGF.6 never runs while another heavy job runs | §2, §9 |

**Scheduling, as stated in the packet the owner accepted.** The list of image records (Step 1) and the download (about 2–8 GB, after the owner's second sign-off) may happen at any time. The packet is silent on Step 2's decode-only eligibility check, so it is treated as a heavy job: it waits for the heavy-job queue of the [owner decisions of 2026-12-11](../../ROADMAP.md#owner-decisions-2026-12-11) together with the timing pilot and all tuning and held-out work, after all six jobs listed there: STRUCT.1/KEYED.1 (tuning, running, then its held-out run), TS.4, RES.2, the scanner comparison, the rename-channel sweep and the c2pa-rs build for C2PA.2 (job 6, added 2026-12-12). Placing IMGF.6 after the two descriptive studies is an exception to the 2026-12-11 rule that gate work runs before descriptive studies, accepted by the owner with the packet; the owner may reorder it.

### Coordinator rulings on the Step 0 choices, 2026-12-12

Draft 2 left four choices open inside, or next to, the text the selection-rules digest covers: three in its Step 0 status, and one raised in the draft-2 review (what happens when a held-out partition comes out short). On 2026-12-12 the coordinator ruled on all four, acting as the owner's delegate while the owner is away and within the direction the owner accepted in D1 and D2.

A non-author review of the first version of these rulings asked for fixes first:
- a deterministic order for the images of one record;
- a committed map format that can express the rules;
- R2 narrowed to D2's variety trigger;
- handling of sibling views in a catalogue;
- Met constituent roles;
- Commons reproductions modelled with `applies to part`;
- freezing, pinning and testing the stratum map;
- ten smaller points.

This draft makes those fixes. The coordinator, still acting within the owner's away window of 2026-12-12, accepts the rulings as revised and records that acceptance here. In the text, each ruling is marked "coordinator ruling as owner's delegate 2026-12-12, revised after non-author review and accepted the same day". The per-archive fields come from the archives' public documentation only (§3.2). No metadata was queried and nothing was downloaded.

| Ruling | What was ruled | Where |
| --- | --- | --- |
| R1: grouping | Group by individual creator ID only. The creator field for each archive: Commons: the file's `creator` (P170), either a Wikidata item or an unknown value with a Wikimedia username (P4174). Met: the `constituentID` of constituents whose role is `Artist`, `Author`, `Designer`, `Maker` or `Photographer`; other roles are ignored and counted. Smithsonian: the text of the `freetext` name entry labelled `Artist`, `Author`, `Creator`, `Maker` or `Photographer` (its public schema has no identifier). All images of one object form one group, and each image has a per-record `imageIndex` that enters the global order. A catalogue keeps one view per record (`catalogue-sibling-view`). Rejected, counted and reported: `missing-group-key`: no creator ID, including anonymous and unknown placeholders; `multiple-creator-keys`: two or more creators; `reproduction-of-work`: a Commons reproduction (P6243, or P518 = analog work). The collection fallback of draft 2 is removed | §3.2, §3.3, §4.1 |
| R2: S1→S2 fallback | As D2 decided, S2 opens only when S1 lacks variety. Fixed now: each of the five strata other than `other` must hold at least 5% of the projected corpus ($20 \cdot P_s \ge P$), tested on a list whose enumeration route and any bound are declared before it is generated. The owner judges at the sign-off of the list. Size does not open S2: a short partition falls under R4. Choosing S2 is a new selection-rules version, re-digested and re-reviewed before any download | §3.2 |
| R3: archives and stratum mapping | Exactly three archives, with pinned documentation sources: Wikimedia Commons (CC0, or public domain in the United States), Smithsonian Open Access (CC0) and The Met Open Access (CC0). One mapping table from each archive's metadata to the six strata, one row per clause: AND within a rule, OR as consecutive rules, match kind `exact` or `word`. The implementation repository commits it as `eval/imgf6/stratum-map.tsv`, which must equal the protocol's table line for line. The verifier checks it, the manifest's SHA-256 covers it, and it is frozen before the list is seen, then pinned in §8 and the identity record. Unmatched records go to `other`, which is counted and reported. Values that match nothing, and unmatched department, unit and tag names, are reported. The verifier needs unit tests on synthetic fixtures | §3.2, §3.3, §3.4, §8 |
| R4: partition shortfall | If either held-out partition has fewer than 2,000 images after Step 3, Step 3 stops before any hashing and the work returns to Step 1 for a larger list; `imgf6-verdict` rechecks it as an error. A verdict on the smaller $N$ was the alternative; stopping was chosen because §12 makes every failed precondition an error and D1's operating characteristics assume $N = 2{,}000$ | §2, §4.2, §12 |

**Open owner question.** Should S1 being too small, rather than lacking variety, open a fallback? D2 names only variety, so a delegate cannot add size. Until the owner answers, a short S1 is handled by R4: Step 3 stops and the list is enlarged within S1.

### Step 0 status: selection-rules digest not filled in

Step 0 (§2) needs:
1. **The owner's decisions D1–D7:** recorded.
2. **Rulings on the choices left open in the digested text §3–§4:** R1–R4, made, reviewed by a non-author, revised and accepted by the coordinator as the owner's delegate on 2026-12-12.
3. **A non-author review:** done. It covered draft 2's changes to §3 (the decided allowlist, the WebP rule and the acquisition note) and rulings R1–R4.
4. **The selection-rules digest over §3–§4:** still to come.

The protocol does not need the reproducer or labeller to be named for that digest: §14.6 places the names in `freeze.json`, before Step 7.

The digest is still all zeros in this draft. It is computed exactly as the header says, in its own commit; that commit completes Step 0, and Step 1 does not begin before it.

### Step 1: the list of image records (not started)

The list of image records is Step 1's candidate manifest: per candidate, the §3.3 fields (source, pinned source ID, licence and its metadata hash, creator key, stratum, byte length, raw-file SHA-256 and format), built from public metadata only, with no image bytes. Step 1 has Step 0 as its prerequisite, and a licence and grouping verifier (`verify_image_manifest.py`) that is reviewed and passing; neither exists yet (no IMGF.6 tool is in the implementation repository). So the list has not been generated and **no metadata query has been made**. When Step 0 is done, Step 1 is:

1. Write the per-source metadata queries for the three S1 archives under the §3.2 record rules (licence mapping, creator field) and §4.1 rejections, fetching metadata records only, never image files, and pin each snapshot (query, date, response SHA-256) in a private acquisition manifest outside every repository.
2. Before generating the list, commit `eval/imgf6/stratum-map.tsv` (§3.4) and declare each archive's enumeration route and any bound (§3.2). Size the candidate pool as §4.2 requires (at least $M = 2{,}000$ and $N = 2{,}000$ after exclusions, deduplication, the sibling rule and the per-group cap) and record the pool size and its reasoning in the manifest.
3. Run the verifier on the manifest (licence allowlist, group keys, image indexes, stratum mapping, no image bytes). Have the verifier and its synthetic-fixture unit tests (§3.4) reviewed. Then give the owner the list with the §3.4 reports: counts per source, stratum, rule, listed value and licence; unmatched names; ignored Met roles; rejection counts by reason; the variety test; and the projected partition sizes.
4. The owner's second sign-off on that list approves the download into `~/traceweave-eval-imgf6` (Step 2). Nothing is downloaded before it. Only if the §3.2 variety test failed on an unbounded list may the owner instead choose S2, as a new selection-rules version.

### 14.1 D1: False-alarm budget ($p / q$), catalogue size ($M$), and held-out negative count ($N$)

Operating characteristics under exact binomial calculations (assuming independence, which overstates precision; see §11):

| Option | Budget $p / q$ (per query) | Target $(M, N)$ | `met` iff $A \le$ | One-sided 95% upper bound at max passing $A$ | $P(\text{met})$ at $\frac{1}{2}\times$ budget | at $1\times$ budget | at $2\times$ budget |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **A (Recommended)** | `1/100` (1.0%) | $M = 2{,}000,\; N = 2{,}000$ | **20** | 0.0145 | 0.998 | 0.559 | 0.0003 |
| **B** | `1/200` (0.5%) | $M = 2{,}000,\; N = 2{,}000$ | **10** | 0.0085 | 0.986 | 0.583 | 0.011 |
| **C** | `1/1000` (0.1%) | $M = 5{,}000,\; N = 5{,}000$ | **5** | 0.0021 | 0.958 | 0.616 | 0.067 |

- **Option A (`1/100` at $M = 2{,}000, N = 2{,}000$)** cleanly separates half from double the budget (0.998 vs 0.0003), aligns directly with the 1.00% natural-image order of magnitude cited in X1, and keeps corpus download size modest (~2–8 GB).
- **Option C (`1/1000` at $M = 5{,}000, N = 5{,}000$)** tests a stricter production-registry target but requires ~2.5× more images (~14,000+ total across tuning + held-out, ~7–20 GB disk).

**Status:** Decided 2026-12-12: option A (`1/100`, $M = 2{,}000$, $N = 2{,}000$).

### 14.2 D2: Corpus source, licence allowlist, and acquisition approval

- **Source:** Choose among **Option S1** (CC0-only multi-archive: Wikimedia Commons CC0 + Smithsonian Open Access CC0 + Met Open Access CC0 — noting draft 1's §4.1 requirement (superseded by R1, which removes the `collection:` group) that museum records lacking individual creator IDs must not collapse an entire department into one 5-image `collection:` group), **Option S2** (Wikimedia Commons CC0 + CC-BY-4.0 structured photographic pool), or **Option S3** (metadata-pinned Open Images / Flickr CC0+CC-BY subset). **Recommendation:** S1 (pure `CC0-1.0` + `PDM-1.0`) for cleanest licensing, or S2 if S1 has insufficient photographic diversity across strata.
- **Storage root:** `TRACEWEAVE_EVAL_DIR` = `~/traceweave-eval-imgf6` (absolute path outside all git working trees, never synced to public storage).
- **Acquisition approval:** Explicit owner sign-off is required both here (source/allowlist) and again at Step 1 once the metadata-only manifest is generated and reviewed, before any image bytes are downloaded.

**Status:** Decided 2026-12-12: Option S1, falling back to S2 only if S1 lacks variety; the test for that, and the exact S1 archives, were ruled by the coordinator as the owner's delegate on 2026-12-12, reviewed and accepted (R2 and R3 in the [rulings](#coordinator-rulings-on-the-step-0-choices-2026-12-12); §3.2). Storage root as above. Second sign-off on the Step 1 list still required; **zero real images acquired**.

### 14.3 D3: Normative arithmetic pin (IMGF.5 follow-up)

- **PDQ:** (a) **Recommended:** contraction-off ThreatExchange C++ / Rust `tw-pdq` / Go `pdq` (`-ffp-contract=off`), which three independent implementations agree on 100% in IMGF.5; or (b) vendored ThreatExchange Python reference (which differs by 2 bits on 4/10,482 compared hashes).
- **ISCC normalization:** (a) **Recommended:** `draft-3` explicit integer/binary64 arithmetic (`traceweave-iscc-normalization-draft-1`, config SHA-256 `38b2dc7c…654d`); or (b) `draft-2` Pillow-13.0.0-defined normalization.

**Status:** Decided 2026-12-12: PDQ (a) and ISCC (a).

### 14.4 D4: Transformation ladder bounds and WebP handling

- **Parameter bounds:** Confirm the §6.1 ladder bounds (JPEG down to `q=30`, downscale to `25%`, crop down to `50%` area, brightness `±15%`, contrast `±20%`, non-dihedral rotations `5°` and `15°`, corner 5% and banner 12% overlays).
- **WebP handling:** Because `draft-2` and `draft-3` accept only `JPEG` and `PNG` (returning `unsupported-format` for WebP), choose:
  - **(a) Recommended:** keep `draft-3` decode scope unchanged; test native WebP as a §6.2 decode-rejection control (`unsupported-format`), and test WebP compression distortion via `webp-q80-to-png` in §6.1; or
  - **(b)** author a `draft-4` image profile pinning `libwebp` version/settings to admit native WebP inputs before freezing IMGF.6.

**Status:** Decided 2026-12-12: ladder bounds confirmed; WebP (a).

### 14.5 D5: Per-extractor gate verdict and PDQ `low-quality` abstention handling

- **Per-extractor verdict:** **Recommended:** report PDQ and ISCC verdicts separately (no combined verdict, matching lane 08). IMGF.6 closes once both extractors have committed, independently reproduced `met` or `negative-result` outcomes.
- **PDQ `low-quality` abstentions on held-out negatives and catalogue:** Choose:
  - **(a) Recommended:** exclude `low-quality` from $N_{\text{pdq}}$ and $M_{\text{enrolled,pdq}}$ only up to symmetric hard 5% caps (`L_neg_pdq * 20 <= N_total_neg` AND `L_cat_pdq * 20 <= M_total_cat`; exceeding either is exit 2 error) and report $L_{\text{neg,pdq}}$, $L_{\text{cat,pdq}}$, and $M_{\text{enrolled,pdq}}$ prominently beside the verdict; or
  - **(b)** count every `low-quality` abstention on an eligible held-out negative as an alarm (strict M3 §1 rule), while keeping the symmetric 5% catalogue abstention cap.

**Status:** Decided 2026-12-12: separate per-extractor verdicts; `low-quality` (a).

### 14.6 D6: Cross-host scope, reproducer, and alarm-audit labellers

- **Host scope:** **Recommended:** single-host (macOS arm64) for IMGF.6, with `crossHost: not-tested` recorded explicitly and Linux x86-64 tracked as a separate follow-up.
- **Named roles:** Owner/coordinator names the independent reproducer (§13) and post-verdict alarm-audit labeller (§12a) in `freeze.json` prior to Step 7.

**Status:** Decided 2026-12-12: single host. The reproducer and the alarm-audit labeller are still to be named by the owner before the freeze.

### 14.7 D7: Execution scheduling boundary

- Confirm that IMGF.6 acquisition and evaluation runs will not run concurrently with M3 or TS.4/PY.4 resource-recording runs on the shared evaluation machine (matching [evaluation-protocol-ts-py.md](evaluation-protocol-ts-py.md) §2).

**Status:** Decided 2026-12-12: IMGF.6 never runs while another heavy job runs. The list of image records and the download may happen at any time (the packet's exemption); the decode-only eligibility check and all tuning or held-out work wait for the heavy-job queue (see "Scheduling" under the decisions recorded above).

---

## 15. Risks and limits

- **Creator-metadata noise:** Public archives sometimes have re-uploads of the same photograph under different usernames; exact-byte and exact-pixel deduplication catches verbatim duplicates, while edited re-uploads remain and count as false alarms (labelled post-verdict in §12a). Smithsonian creator keys are name strings, and keys are not linked across archives (§4.1).
- **Coarse strata:** The §3.4 tables use department, unit, tag and category words, not image content, so a stratum is a coarse label and `other` may be large. Restricting to records with one named creator also drops most anonymous antiquities and specimens. The §3.2 variety test makes the result visible at the sign-off of the list; it does not correct it.
- **Catalogue-size scaling:** Per-query false-match probability grows with catalogue size $M$ (roughly linear at low rates, across $8 \times M$ dihedral comparisons). Results at $M = 2{,}000$ do not linearly guarantee rates at $M = 100{,}000$ or $M = 10^7$ without re-measurement.
- **ISCC 64-bit collision floor:** ISCC Image-Code v0 has only 64 bits (vs 256 bits for PDQ) and no quality abstention floor; at $M \ge 2{,}000$ with 8 dihedral variants, ISCC may exhibit a higher false-match rate or require a very tight threshold ($T_{\text{iscc}} \le 3$) that lowers transformation recall. A `negative-result` for ISCC is an expected, informative research outcome.
- **Decoder dependence:** Natural-image JPEG files vary in chroma subsampling, progressive scans, and EXIF/ICC metadata; results bind to the pinned Pillow / libjpeg-turbo decode settings (§3.3) and do not claim cross-decoder equality.
- **Unobserved real-image distribution:** No real images were inspected while drafting this protocol; pilot measurements at Step 4 may surface unexpected format/mode/quality distributions, which can be handled only by pre-freeze rulings (Step 5) that leave the selection rules unchanged or by a new versioned draft.
