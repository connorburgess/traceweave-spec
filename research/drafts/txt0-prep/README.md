# TXT-0 / TXT.6 Candidate Preparation Tables (Unapproved Draft)

**Status: unapproved candidate prep tables for owner sign-off.** Zero prose texts have been downloaded. No URLs, Project Gutenberg identifiers, or revision checksums have been guessed; every candidate record is explicitly marked `needs-verified-metadata-lookup` pending read-only metadata pinning before Step 0 freeze. PAN-PC-10 (`TXT.5`, Zenodo `3250123`) remains strictly separate and deferred (`OD-TXT-4` (a)).

This directory prepares the pre-download artefacts required by [`text-evaluation-protocol.md`](../text-evaluation-protocol.md) (`txt0-eval-draft-1`) and the owner decisions recorded on 2026-12-12 (`OD-TXT-1` through `OD-TXT-8`). It edits neither `ROADMAP.md` nor `research/work-queue.md`, changes no gate status, and authorizes no corpus download.

## Files

| File | Purpose | Protocol / decision reference |
| --- | --- | --- |
| [`candidate-prose-record-list.json`](candidate-prose-record-list.json) | 48 candidate public-domain English author/work groups with metadata schema, licence/edition verification fields, boilerplate policy, and split/exclusion rule summary | §3, §4, `OD-TXT-2` (a), `OD-TXT-4` (a), `OD-TXT-5` (a), `OD-TXT-6` (a) |
| [`synonym-table-draft.json`](synonym-table-draft.json) | 300 unambiguous lowercase single-word English synonym pairs for `lexical-sub` (`1-in-12` eligible words) | §6.3, `OD-TXT-7` (a) |
| [`ocr-typos-draft.json`](ocr-typos-draft.json) | Ordered directional OCR confusion table and transposition fallback for `ocr-typo-noise` (`1-in-20` words, `L >= 4`) | §6.3, `OD-TXT-7` (a) |

## Candidate open-prose record list (`candidate-prose-record-list.json`)

### Scale and genre balance (`OD-TXT-2` (a))

- **48 distinct author/work groups** (`1` primary document per group): `24` tuning (`12` fold S + `12` fold E) and `24` held-out (`N = 276` unordered cross-group held-out negative searches; `12` disjoint group pairs).
- **False-alarm budget:** `1/20` (`p = 1, q = 20`; held-out `met` iff `A <= 13` at `N = 276`).
- **6 balanced genres (8 groups each)** so the §7 `same-genre` stratum has even representation:
  - `fiction-novel` (8)
  - `fiction-short` (8)
  - `nonfiction-essay` (8)
  - `nonfiction-science` (8)
  - `nonfiction-philosophy` (8)
  - `history-biography-public` (8, including 2 US federal public-domain works under 17 U.S.C. section 105)

### Public-domain provenance and metadata verification

Every candidate entry is an original English-language work selected to avoid uncertain copyrights and modern translation rights:

- **Individual-author works (46 groups):** originally published in English in or before 1924 (pre-1928 US public domain) by authors who died in or before 1952 (life+70 expired worldwide).
- **US federal public-domain works (2 groups):** `work:us-federal-pd:lincoln-public-papers` and `work:us-federal-pd:us-founding-charters`, public domain under 17 U.S.C. section 105 and also published by 1920.
- **No guessed URLs or IDs:** `sourceUrl`, `pinnedRevisionOrChecksum`, and `licenceFileSha256` are `null`, and `licenceVerification.metadataVerificationStatus` is `"needs-verified-metadata-lookup"` on every entry. Verified read-only metadata pinning (without downloading prose bodies until owner sign-off) happens before the Step 0 selection-rules freeze.
- **Size safety:** all 48 works are chosen so their plain-text UTF-8 editions sit comfortably below the §3.4 `maxInputBytes = 1,048,576` (1 MiB) cap and well above the `16`-token floor.
- **Archive boilerplate policy (§15):** each entry declares `archiveBoilerplatePolicy` (`strip-archive-header-footer-recorded-spans` for archive editions; `raw-source-no-archive-wrapper` for raw federal texts) so `boilerplate-affix` and `boilerplate-control` remain clean and auditable.

### Split, deduplication, and exclusion rules (§3.2–§4.3)

- **Walk order:** `SHA-256("traceweave-txt0-select-v1\n" || groupId)` ascending.
- **Train / held-out split:** `SHA-256("traceweave-txt0-split-v1\n" || groupId)` ascending; first `floor(G/2)` groups (`24`) are `held-out`, remaining `24` are `tuning`.
- **Tuning folds:** `SHA-256("traceweave-txt0-fold-v1\n" || groupId)` ascending; first `floor(G_tuning/2)` (`12`) are `fold-S`, remaining `12` are `fold-E`. Split assignment is computed mechanically at Step 4 after acquisition, not pre-assigned in this draft.
- **Cross-group deduplication (§4.1):** reject cross-group exact-byte duplicates (`duplicate-bytes`) and cross-group `text-plain` folded-token-stream duplicates (`duplicate-token-stream`).
- **Exclusions (§3.5):** unconditionally exclude all files from `connorburgess/traceweave-spec` and `connorburgess/traceweave` (including the 11 `e-txt-1` files and `test-vectors/extraction-text/`), all private or non-public text, modern copyrighted translations/editorial introductions, and PAN-PC-10.
- **Fail-closed licence check (§3.3):** any missing, changed, or disallowed licence at acquisition exits `1` and stops; no prose is ever committed to git.
- **Exclusion bounds (§3.4):** `(lex_error + under_16) * 20 <= passed` overall (`<= 5%`) and `(lex_error_f + under_16_f) * 4 <= passed_f` per held-out source family (`<= 25%`); violations exit `2` (`error`).
- **Replacements (§4.3):** up to `8` replacement groups in committed walk order if a group fails §3.4 or §4.1; a 9th stops acquisition and returns to the owner.
- **Storage (`OD-TXT-5` (a)):** `~/traceweave-eval-txt0` outside every git repository, never synced, with at least `20 GB` free disk margin (`10 GB` operator minimum).

## Fixed transformation tables (`OD-TXT-7` (a))

### Synonym table (`synonym-table-draft.json`)

- **300 pairs** (within `OD-TXT-7`'s 200–500 pair range), distributed across A–Z.
- Every key and value is a single lowercase ASCII word (`^[a-z]+$`, `key != value`), matching `text-plain` `folded` token values directly with no stemmer or external model.
- Applied by `lexical-sub` (`excerpt` `B1`–`B6`) to every 12th eligible token (`0`-based eligible indices `11, 23, 35, ...`), preserving all-uppercase, title-case, or lowercase casing from the original token.
- Once approved and frozen, its SHA-256 is recorded as `synonymTableSha256` in `eval/txt0/freeze.json` and `cases.jsonl`.

### OCR confusion / typo table (`ocr-typos-draft.json`)

- Encodes the exact §6.3 `ocr-typo-noise` rule (`excerpt` `B1`–`B6`):
  - Select token `t` (with Unicode scalar length `L >= 4`) iff `u(caseId || "|ocr", t) mod 20 == 0`.
  - Apply the first matching directional substitution in fixed order at its leftmost occurrence: `m->rn`, `rn->m`, `l->1`, `1->l`, `O->0`, `0->O`, `cl->d`, `ri->n`.
  - If none matches, transpose Unicode scalar values at `0`-based indices `floor(L/2) - 1` and `floor(L/2)`.
- Annotates `uts39SkeletonCollides: true` on the first six rules (`m<->rn`, `l<->1`, `O<->0`) to document the expected `folded` vs `skeleton` contrast.

## Required before Step 0 freeze and Step 2 acquisition

1. Non-author review of this prep PR.
2. Read-only metadata lookup to pin verified `sourceUrl`, `pinnedRevisionOrChecksum`, and `archiveBoilerplatePolicy` details for each approved entry (plus optional reserve walk entries for §4.3) without downloading prose texts.
3. Explicit owner sign-off on the pinned open-prose record list and transformation tables (`OD-TXT-4` (a), `OD-TXT-7` (a)).
4. Naming the primary and secondary non-author alarm-audit labellers before Step 7 (`OD-TXT-8`).
