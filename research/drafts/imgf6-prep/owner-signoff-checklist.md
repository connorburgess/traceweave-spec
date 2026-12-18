# IMGF.6 owner sign-off checklist (unapproved prep draft)

> **Status: unapproved preparation artifact for owner sign-off. Zero real images have been downloaded, zero archive metadata has been queried, and zero reference binaries have been built.**

This checklist accompanies [image-evaluation-protocol.md](../image-evaluation-protocol.md) (`imgf6-eval-draft-3`) and [`image-record-list.schema.json`](image-record-list.schema.json). It is **not part of the protocol**; where anything here differs from `image-evaluation-protocol.md`, the protocol governs.

---

## 1. Decisions already recorded (2026-12-12)

Owner decisions D1–D7 and delegate rulings R1–R4 (reviewed, revised, and accepted 2026-12-12) settle the baseline rules:

- **D1 (scale & budget):** Option A — `1/100` per-query false-alarm budget ($p=1, q=100$), $M = 2{,}000$ held-out catalogue images and $N = 2{,}000$ held-out negative queries (`met` iff $100 \cdot A \le N$; at $N = 2{,}000$, $A \le 20$).
- **D2 (source & storage):** Option S1 (CC0 / public-domain only across three archives), falling back to S2 only if S1 lacks variety (§3.2, R2). Storage root `TRACEWEAVE_EVAL_DIR = ~/traceweave-eval-imgf6`, outside every repository, never synced. **Second owner sign-off on the Step 1 record list is required before any image download.**
- **D3 (reference arithmetic):** PDQ (a) contraction-off C++ / Rust `tw-pdq` / Go `pdq`; ISCC (a) `draft-3` explicit integer/binary64 normalization (`traceweave-iscc-normalization-draft-1`).
- **D4 (edits & WebP):** §6.1 ladder confirmed; WebP (a) — `JPEG` and `PNG` only (`WEBP` rejected as `unsupported-format` in §6.2 control; WebP compression distortion tested via `webp-q80-to-png`).
- **D5 (verdicts & refusals):** Separate per-extractor verdicts for PDQ and ISCC; PDQ `low-quality` (`quality <= 49`) excluded from $N_{\text{pdq}}$ and $M_{\text{enrolled,pdq}}$ up to symmetric hard 5% caps (exit 2 error if exceeded), reported beside the verdict.
- **D6 (host & roles):** Single host (macOS arm64, `crossHost: not-tested`); reproducer and alarm-audit labeller still to be named before Step 7 freeze.
- **D7 (scheduling):** Never runs concurrently with another heavy job.

---

## 2. S1 source candidates and fail-closed record rules

Option S1 draws from **exactly three archives** (documented in `image-evaluation-protocol.md` §3.2, R3; no archive metadata has been queried and no record URLs or IDs are listed here):

| `source` | Archive | Enumeration route (metadata only) | Pinned record ID | `imageIndex` | Allowed S1 licence | Creator key (§4.1) |
| --- | --- | --- | --- | --- | --- | --- |
| `commons` | Wikimedia Commons | Pinned Commons query (MediaWiki imageinfo + Wikibase structured data, Wikibase best-rank rule) | `pageid`, `revid`, `sha1` | `0` | `P275 = Q6938433` → `CC0-1.0`; or `P6216 = Q19652` with `P1001 = Q30` → `PDM-1.0` | `P170` item `wd:Qn`, or `somevalue` + `P4174` `user:<name>` (no free-text `P2093`, URL `P2699`, or uploader) |
| `met` | The Met Open Access | `/public/collection/v1/objects` + per-object records (never retired `/search`) | `objectID` | `0` (`primaryImage`); `1+` (`additionalImages`) | `isPublicDomain = true` → `CC0-1.0` | `constituents[].constituentID` for role in `{Artist, Author, Designer, Maker, Photographer}` |
| `smithsonian` | Smithsonian Open Access | AWS Open Data snapshot at pinned date (EDAN 1.09) | `record_ID` | 0-based `media` array index (`type = Images`, `usage.access = CC0`) | Record `metadata_usage.access = CC0` and media `usage.access = CC0` → `CC0-1.0` | `freetext` `name` entry with label in `{Artist, Author, Creator, Maker, Photographer}` |

**Fail-closed rejections at Step 1 manifest walk (counted per source, reported at sign-off):**
- Any licence outside `CC0-1.0` or Commons US-PD `PDM-1.0` (including `CC-BY-*`, `CC-BY-SA-*`, `CC-BY-NC-*`, `CC-BY-ND-*`, custom/missing).
- `missing-group-key`: missing/empty creator key, Commons `Q4233718` (anonymous) / `Q24238356` (unknown) / `P3831` role anonymous/unknown, or Met/Smithsonian normalized name starting with `unknown`, `unidentified`, or `anonymous`.
- `multiple-creator-keys`: more than one distinct creator key on a record.
- `reproduction-of-work`: Commons file with `P6243` (`digital representation of`) or `P518 = Q112134971` (`analog work`).
- Format outside `JPEG` / `PNG` (native WebP is rejected per D4(a)).

---

## 3. Deterministic sampling, stratification, and verification recipe

1. **Complete Step 0 (spec repository):** Fill in and commit the §3–§4 **selection-rules digest** in `research/drafts/image-evaluation-protocol.md` (no Step 1 work starts before this commit).
2. **Freeze stratum map & verifier (implementation repository):** Commit `eval/imgf6/stratum-map.tsv` matching `image-evaluation-protocol.md` §3.4 line for line, plus `verify_image_manifest.py` and its synthetic-fixture unit tests covering licence branches/rank handling, all rejection reasons, all stratum rules in first-match order, `imageIndex` rules, and creator-key normalization (NFKC, `str.lower()`, whitespace, placeholders).
3. **Enumerate metadata only (zero image bytes):** Declare each archive's enumeration route, pinned snapshot date/SHA-256, and optional record cap (ascending `SHA-256("traceweave-imgf6-list-v1\n" || source || ":" || sourceId)` order). Size the pool so both held-out partitions reach $\ge 2{,}000$ images after 5% decode exclusion, exact dedup, catalogue sibling pruning, and $K_{\max} = 5$.
4. **Validate & run variety test:**
   - Validate the manifest JSON against [`image-record-list.schema.json`](image-record-list.schema.json).
   - Run `verify_image_manifest.py` to recompute every record's `licence`, `creatorKey`, `imageIndex`, `stratum`, and `stratumRule`, check `eval/imgf6/stratum-map.tsv` against the pinned spec commit, and report: counts per source/stratum/rule/listed-value/licence; unmatched Met departments/classifications/tags and Smithsonian unit codes; top-100 Commons `other` words; ignored Met constituent roles; rejections by reason; projected partition sizes $H_c, H_n$; and the **§3.2 variety test** ($20 \cdot P_s \ge P$ for each of the five non-`other` strata on the projected corpus).
   - If any listed value matches zero records and its archive spelling is identifiable, apply all such spelling corrections together in one new selection-rules version (re-digested and non-author reviewed) before judging the variety test (§3.4).
   - If a bounded list fails the variety test, regenerate with a larger bound or unbounded before considering S2 (§3.2).
5. **Owner second sign-off:** Present the validated Step 1 list and `verify_image_manifest.py` report to the owner. **No image bytes are downloaded before explicit approval.**
6. **Step 2–3 (post-sign-off):** Download approved bytes into `~/traceweave-eval-imgf6/corpus/`, verify `sha256`, `byteLength` ($\le 64$ MiB), fail-closed licence metadata, and decode-only eligibility (§3.3, $\le 5\%$ decode exclusion bound); deduplicate globally in `SHA-256("traceweave-imgf6-global-order-v2\n" || group_id || "\n" || sourceId || "\n" || imageIndex)` order (exact raw `sha256` and decoded RGB `pixelSha256`); split groups in `SHA-256("traceweave-imgf6-split-v1\n" || group_id)` order at `15% / 30% / 65%`; prune `catalogue-sibling-view` in catalogue partitions; apply $K_{\max} = 5$; commit `eval/imgf6/splits.tsv` (stopping with nothing committed if either held-out partition is $< 2{,}000$, R4).

---

## 4. Reference arithmetic build and pinning checklist (D3)

*No downloads or builds are performed in this preparation step. Every item below is verified and recorded in `identity.json` before Step 8 held-out hashing:*

- [ ] **PDQ reference C++ baseline (D3 (a)):** ThreatExchange C++ at commit `9f627fb1…` built with `-std=c++11 -O2 -fno-fast-math -ffp-contract=off` (IMGF.5 baseline: 240/240 IMGF.2 vector hashes and 11,200/11,200 synthetic hashes in 100% agreement with Rust and Go at `3f8db38`).
- [ ] **Stamped Rust `tw-pdq` and Go `pdq` binaries:** Built from the pinned implementation commit; fresh `check_vectors.py` run against all 30 `pdq/data` vectors passes with clean tree; live byte-for-byte hash and quality parity enforced on 100% of held-out catalogue entries, 100% of held-out negatives, 1-in-20 positives, and 100% of hitting/abstaining positives (any single-bit divergence exits 2).
- [ ] **ISCC `draft-3` integer/binary64 normalization (D3 (a)):** `traceweave-iscc-normalization-draft-1` (tolerant border trim tol=16 max 16 passes; `L = floor((19595*R + 38470*G + 7471*B + 32768) / 65536)`; IEEE-754 binary64 / fixed-point `2^22` bicubic 32×32 resize; extraction config SHA-256 `38b2dc7c534cc93e321160a9bba1f885e0106f8212760559d0c744f4ddb8654d`) + `iscc-core` `1.5.0` `soft_hash_image_v0`, verified against the 15+1 `draft-3` fixtures and `iscc-core` 1.5.0 conformance vectors.
- [ ] **Decode & transform codec versions pinned:** Exact Python, Pillow, `libjpeg-turbo`, and `libwebp` (for `webp-q80-to-png` and the §6.2 native WebP `unsupported-format` rejection control only) versions recorded in `identity.json`.
- [ ] **Offline network-denial probe:** Steps 7–8 run under OS network denial (`sandbox-exec` deny-network on macOS / `scripts/offline` on Linux) with loopback probe confirmed refused (`EPERM`/`EACCES`) before reading any image.

---

## 5. Open owner items required before download and freeze

| # | Item | When needed | Current state / decision needed |
| --- | --- | --- | --- |
| 1 | **§14 open question (S1 shortfall → S2 fallback?)** | Before Step 1 list sign-off | D2 opens S2 only when S1 fails the 5% variety test (R2); an undersized S1 partition ($< 2{,}000$) currently stops at Step 3 and enlarges within S1 (R4). **Owner choice:** keep R4 (size stays within S1), or allow a too-small unbounded S1 to open S2 (as a new selection-rules version)? |
| 2 | **Step 1 record list (second sign-off)** | Before Step 2 download | Not yet generated (awaits Step 0 digest commit and reviewed `verify_image_manifest.py`). Owner approves the validated S1 list and verification report before any bytes are downloaded to `~/traceweave-eval-imgf6`. |
| 3 | **Independent reproducer (§13, D6)** | Before Step 7 `freeze.json` | **Open slot:** `[TBD — owner to name]`. Reruns Step 8 from the frozen commit and pinned manifest on their own corpus root and confirms byte-identical outputs. |
| 4 | **Post-verdict alarm-audit labeller (§12a, D6)** | Before Step 7 `freeze.json` | **Open slot:** `[TBD — owner to name]`. Non-author labeller classifying up to 50 held-out negative false alarms after `imgf6-verdict` runs (never alters verdict). |
| 5 | **Heavy-job queue placement (D7)** | Before Step 2 decode check | Confirm IMGF.6 decode-eligibility, pilot, tuning, and held-out runs stay in their assigned single-slot queue position (list generation and post-sign-off download may run independently). |
