# Independent wording review: C2PA side-by-side display copy (C2PA-OD-6)

- **Date:** 2026-12-19
- **Scope:** Independent wording review of the proposed C2PA side-by-side (dual-receipt) display and rendering copy in [c2pa-interop-design.md](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) §3.3, approved for independent review by the owner on 2026-12-12 ([ROADMAP.md](../../ROADMAP.md#owner-decisions-2026-12-12-c2pa), C2PA-OD-6).
- **Reviewed at:** `origin/main` commit `1f8fcaf20e6eea56b4186bbe9c71e0dae32941cb`
- **Sources audited against:**
  - [research/drafts/c2pa-interop-design.md](../drafts/c2pa-interop-design.md) (§1–§5, especially §3.3 lines 148–219 and §4.2–§4.3)
  - [research/drafts/c2pa-mapping.md](../drafts/c2pa-mapping.md) (§0, §1.8, §2.5, §4.1, §6–§9)
  - [spec/registration-record.md](../../spec/registration-record.md) (§4.7, §9.1, §10, §11 required fixed notices and allow-list rules, §15 S12)
  - [ROADMAP.md](../../ROADMAP.md) (C2PA.1–C2PA.3 and Owner decisions, 2026-12-12: C2PA)
  - Checker reference: [test-vectors/registration/check_registration.py](../../test-vectors/registration/check_registration.py) (`TEMPLATES`, `DENY_TEXT`, `ORDER_TEXT`, `REQUIRED_SENTENCES`, `CODES`) and [research/reviews/ci6-rendering-review.md](ci6-rendering-review.md)
- **Status note:** This review changes no normative specification, schema, fixture, or roadmap gate status. C2PA.1 and C2PA.2 remain open, and C2PA.3 remains in force: Traceweave makes no C2PA compatibility or interoperability claim.
- **Verdict:** **Changes requested before adoption into `spec/registration-record.md` §11 or shipping with Option C fixtures** (4 blocking findings, 4 should-fix findings, 3 non-blocking notes).

---

## 1. Line-by-line audit of `c2pa-interop-design.md` §3.3

Each proposed rendering block and line in [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (lines 200–218) was checked against four criteria:

1. **C2PA.3 and version truthfulness:** no premature compatibility/interoperability claim, and no claim of C2PA 2.5 validation while pinned `c2pa-rs` `c2pa-v0.92.2` declares `C2PA_VALIDATOR_VERSION = "2.4.0"`.
2. **`spec/registration-record.md` §11 notices:** exact preservation of the three mandatory Traceweave sentences and full parity on non-authorship, non-originality, non-first-creation, non-ownership, non-permission, and non-comparison of times across both sides.
3. **Owner 2026-12-12 D1–D11 boundaries:** Option A (detached cross-reference) + Option C (verify-only side-by-side view) first; Option B opt-in later; D4–D6, D8, D9, and D11 stay "export nothing / no resolver"; D3 `org.traceweave.*` stays local and unpublished; D10 bounded round-trip wording.
4. **Plain-language clarity for a first-time reader:** understandable without spec jargon, and never conflating C2PA manifest signatures/assertions/soft bindings with Traceweave registration or comparison outcomes.

| Ref | Proposed line / block (`c2pa-interop-design.md` §3.3) | C2PA.3 / 2.4.0 vs 2.5 | §11 notices | 2026-12-12 D1–D11 | Plain-language clarity | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| **L1** | Standard Traceweave §11 lines (`Simulated: ...` first if simulated, 128-bit key prefixes, per-signature bounds, §4.7 `aiUse` disclaimer) | Pass | Pass (see **N1** for conditional agent/CI sentences) | Pass | Pass | Pass with note (**N1**) |
| **L2** | Three mandatory fixed Traceweave sentences unchanged | Pass | Exact byte-for-byte match with `spec/registration-record.md` §11 | Pass | Pass | Pass |
| **L3a** | `C2PA manifest <manifestId> (SHA-256 <first 8 hex>…<last 4 hex>): well-formed <yes/no>; valid <yes/no>; trusted under your C2PA trust list <yes/no>.` | Line omits version (pass), but paired JSON hardcodes `"c2paVersion": "2.5"` (**B2**) | Missing corrupted/unparseable `manifestId: null` variant and slot regex (**B3**, **SF4**) | D8 manifest store hash is fine for read-only Option C once serialized, but ambiguous as bare `SHA-256` (**SF1**) | `valid` is jargon easily misread as "authentic"; bare `SHA-256` could be misread as file digest (**SF1**); omits offline snapshot date (**SF3**) | **Blocking (B2, B3)** + **Should-fix (SF1, SF3, SF4)** |
| **L3b** | `C2PA hard binding: <matches exact file bytes / matches file bytes excluding manifest ranges / does not match / not checked>.` | Pass | Pass | Violates T-C1 if `match` renders `matches exact file bytes` for C2PA A.8 NFC-normalized text (**B4**) | `C2PA hard binding` is spec jargon; `not checked` drops §11's "because no file was supplied" clarity (**SF1**) | **Blocking (B4)** + **Should-fix (SF1)** |
| **L3c** | `C2PA claim time-stamp (sigTst2): <valid / invalid / untrusted-root> (<genTime>); separate from Traceweave time evidence and not a creation time.` (and `absent.` variant) | Pass | Prints `(<genTime>)` even when `invalid` / `null` or `untrusted-root`, contradicting §11's no-untrusted-bound discipline (**B3**) | Pass (preserves S12 / T-C3 separation) | Raw enum `untrusted-root` in user-facing copy (**SF1**); `absent.` variant is clear | **Blocking (B3)** + **Should-fix (SF1)** + note (**N3**) |
| **L3d** | `C2PA manifest: none present.` | Pass | Pass | Pass | Clear, neutral, does not guess why absent | Pass |
| **L3e** | `Cross-reference between C2PA manifest and Traceweave registration: <consistent (<relation>) / divergent / none present>.` | Pass | Pass | Surfaces `found-by-soft-binding` while D4/D5/D6/D11 stay "export nothing / no resolver" (**B4**); hides Option A vs future Option B source (**SF2**) | `consistent (found-by-soft-binding)` conflates soft lookup with consistency/comparison (**B4**); raw kebab-case `<relation>` tokens and unexplained `divergent` (**SF1**) | **Blocking (B4)** + **Should-fix (SF1, SF2)** |
| **L4** | `C2PA manifest verification and Traceweave registration verification use separate trust policies; neither establishes the other, and neither proves authorship or first creation.` | Pass | Incomplete: omits `originality`, `ownership`, `permission`, cross-system time non-comparison, and separation from Traceweave comparison outcomes (**B1**) | Pass | Clear structure, but "proves" differs from §11's "does not show" style (**B1**) | **Blocking (B1)** |

---

## 2. Detailed findings

### Blocking findings

#### B1. Fixed coexistence sentence (L4) omits three of §11's five `notShown` properties, cross-system time non-comparison, and separation from comparison outcomes
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (lines 215–216).
- **Problem:** The proposed fixed coexistence sentence reads:
  > `C2PA manifest verification and Traceweave registration verification use separate trust policies; neither establishes the other, and neither proves authorship or first creation.`
  1. **Missing `notShown` properties:** `dualReceipt.notShown` (line 185), §1.2 (line 27), and [spec/registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4) all list five things not shown: **authorship, originality, first creation, ownership, and permission**. Because Block 2's first sentence begins `"It does not show ..."` (referring to the Traceweave registration), listing only `authorship` and `first creation` in the coexistence sentence leaves a reader free to assume that a C2PA manifest *does* show originality, ownership, or permission.
  2. **Missing cross-system time non-comparison (T-C3):** Block 2's third sentence says `"Comparing the times of two registrations does not show which was made first."` In a side-by-side view, a user can see both a C2PA `sigTst2` time and a Traceweave `notAfterQuorum` bound. Without stating that comparing C2PA and Traceweave times does not show creation order, the coexistence notice leaves T-C3's residual risk ("need clear rendering text explaining that neither is a creation time") only half-covered.
  3. **Missing separation from Traceweave comparison outcomes and C2PA assertions:** A C2PA manifest records what its signer asserted (for example, `c2pa.created` or `c2pa.actions`), and neither C2PA signatures/assertions nor a Traceweave registration is a Traceweave content-comparison result.
  4. **Style consistency:** `spec/registration-record.md` §11 intentionally uses `"does not show"` rather than legalistic `"proves"`.
- **Required fix:** Expand the fixed coexistence sentence (or pair it with a second short fixed sentence) so it covers all five `notShown` items for both systems, states that a C2PA manifest records only what its signer asserted, states that comparing times across C2PA and Traceweave does not show creation order, and clarifies that neither is a Traceweave content-comparison result. See §4 below for concrete drop-in wording.

#### B2. Paired §3.3 dual-receipt schema hardcodes `"c2paVersion": "2.5"`, conflicting with C2PA.3 and pinned `c2pa-v0.92.2` (`2.4.0`)
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (line 164) and §4.2 (lines 257–258).
- **Problem:** Under the owner's 2026-12-12 decision C2PA-OD-1 (D1) recorded in [ROADMAP.md](../../ROADMAP.md#owner-decisions-2026-12-12-c2pa), C2PA 2.5 is the pinned mapping version, **but** pinned `c2pa-rs` at `c2pa-v0.92.2` declares `C2PA_VALIDATOR_VERSION = "2.4.0"` and `C2PA_GENERATOR_VERSION = "2.2.0"` in `sdk/src/spec_versions.rs`. C2PA 2.5 validation is therefore **unconfirmed**, and C2PA.1 remains open.
  - The proposed user-facing rendering lines (L3a–L3e) correctly avoid claiming "C2PA 2.5".
  - However, the paired Option C JSON output right above them (line 164) hardcodes `"c2paVersion": "2.5"` alongside `"tool": {"name": "c2pa-rs", "version": "<pinned>", "commit": "<40 hex>"}`. Emitting `"c2paVersion": "2.5"` from a `c2pa-v0.92.2` run would misreport a 2.4.0 validator as having validated against C2PA 2.5, violating C2PA.3's truthfulness boundary.
- **Required fix:** Replace the hardcoded `"c2paVersion": "2.5"` in the dual-receipt schema with the validator version actually reported by the pinned tool (for example, `"validatorSpecVersion": "<reported by tool, e.g. 2.4.0>"`), keeping any mapped/target spec version clearly separate if recorded at all. State explicitly in §3.3 that no user-facing rendering line may claim C2PA 2.5 validation unless the pinned tool declares and passes 2.5 validation.

#### B3. Template failures on malformed manifests (`manifestId: null`) and invalid/untrusted `sigTst2` (`genTime: null`)
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (lines 208 and 210).
- **Problem:**
  1. **Malformed manifest (`L3a`):** §4.2 (`rt-stripped-asset`) covers an asset whose embedded C2PA manifest was "stripped (or corrupted)". When a manifest store is present (`present: true`) but corrupted (`wellFormed: false`), the validator may be unable to extract a `manifestId`. Line L3a requires `<manifestId>` with no malformed/unparsed variant, and imposes no grammar restriction on `<manifestId>` (allowing untrusted bytes or prose from a hostile manifest into an allow-listed line).
  2. **Invalid or untrusted `sigTst2` (`L3c`):** The JSON schema (line 176) defines `"sigTst2": {"present": true, "status": "valid | invalid | untrusted-root | absent", "genTime": "<YYYY-MM-DDTHH:MM:SSZ | null>"}`. Line L3c unconditionally formats `(<genTime>)`. If `status` is `"invalid"` and `genTime` is `null`, the template produces broken output (`invalid (null)`). Worse, if `status` is `"invalid"` or `"untrusted-root"` and a `genTime` is present, displaying `(<genTime>)` inline presents an unverified or untrusted timestamp alongside Traceweave's verified time bounds—breaking the discipline in [spec/registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4), which never renders an invalid or untrusted time source as a bound.
- **Required fix:**
  - Add a dedicated L3a variant for `present: true` with `wellFormed: false` (e.g. `C2PA manifest (manifest store SHA-256 <first 8 hex>…<last 4 hex>): unreadable or malformed; not verified.`), and restrict `<manifestId>` in the well-formed template to a closed URN syntax (`urn:(c2pa|uuid):[A-Za-z0-9._:-]+`, no whitespace or punctuation injection).
  - Split L3c by status: print `(<genTime>)` **only** when `status == "valid"` (and `genTime` is a strict UTC `YYYY-MM-DDTHH:MM:SSZ`); for `invalid`, omit `genTime` entirely; for `untrusted-root`, either omit `genTime` or explicitly label it `untrusted signing-claim time-stamp (not counted)`.

#### B4. Exact-byte conflation in L3b (`hardBindingOutcome: "match"`) and D11 / soft-binding leakage in L3e (`found-by-soft-binding`)
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (lines 209 and 214) and Option A/C `relation` enums (lines 107, 182).
- **Problem:**
  1. **T-C1 violation in L3b:** Line L3b renders `hardBindingOutcome == "match"` as `matches exact file bytes`. Per §2.1, §2.3 (T-C1), §3.1 rule 4, and [c2pa-mapping.md §4.1](../drafts/c2pa-mapping.md#41-artifact-digest-versus-hard-binding), a C2PA A.8 unstructured-text hard binding hashes **NFC-normalized text**, not raw stored file bytes, even when `exclusions` is empty. Rendering `matches exact file bytes` for an A.8 binding is factually false. Similarly, `c2pa.hash.boxes` (standard for JPEG/PNG) hashes container boxes rather than a single contiguous byte range excluding manifest bytes.
  2. **D11 boundary and T-C7 conflation in L3e:** Line L3e renders `Cross-reference between C2PA manifest and Traceweave registration: consistent (<relation>)`, where `<relation>` includes `found-by-soft-binding`. Under the owner's 2026-12-12 decisions ([ROADMAP.md](../../ROADMAP.md#owner-decisions-2026-12-12-c2pa)), D4 (PDQ), D5 (ISCC), D6 (token catalogues), and D11 (resolvers) all stay at "export nothing / none until the RES gates". Printing `consistent (found-by-soft-binding)` in Stage 1 Option C both anticipates a deferred resolver path and places the word `consistent` next to a soft-binding lookup—inviting a first-time reader to confuse a C2PA soft-binding manifest lookup with a Traceweave comparison `match` or exact-byte match (T-C7).
- **Required fix:**
  - In L3b, restrict `matches exact file bytes` strictly to `c2pa.hash.data` with no exclusions on non-A.8 assets (matching §3.1 rule 4); add an explicit non-exact-byte phrase for `c2pa.hash.boxes` / excluded-range matches and for A.8 normalized-text matches (e.g. `matches normalized text (not raw file bytes)`).
  - In L3e for Stage 1 (Option A + Option C under the 2026-12-12 D11 boundary), restrict rendered `consistent` relations to exact/structural byte links (`same-bytes`, `bytes-minus-exclusions`, `derived-copy`, rendered in plain language; see **SF1**). Exclude `found-by-soft-binding` from Stage 1 Option C allow-list templates until D11 is lifted, and if ever added later, never label it `consistent` without explicitly stating that it is a C2PA soft-binding lookup pointer and not a Traceweave comparison match.

---

### Should-fix findings

#### SF1. Plain-language clarity for a first-time reader (L3a, L3b, L3c, L3e)
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (lines 208–214).
- **Problem:** Several tokens in the proposed copy are C2PA spec jargon or raw JSON enum values that confuse a newcomer:
  - **L3a:** `valid yes; trusted under your C2PA trust list no` — a first-time reader easily reads `valid yes` as "the claim is true / authentic". Clarifying what `valid` checks (e.g. `structure well-formed <yes/no>; signature and file hashes valid <yes/no>; signer trusted under your C2PA trust list <yes/no>`) prevents that misreading. Also, `(SHA-256 <first 8 hex>…<last 4 hex>)` mirrors Traceweave's file-digest line (`Registration of <name> (SHA-256 ...)`), so a reader may mistake the C2PA manifest store hash (D8) for the file's SHA-256; writing `(manifest store SHA-256 <first 8 hex>…<last 4 hex>)` removes the ambiguity.
  - **L3b:** `C2PA hard binding` is C2PA specification terminology; writing `C2PA file hash (hard binding)` makes it immediately clear to a non-specialist. When `hardBindingOutcome == "not-supplied"`, use `not checked, because no file was supplied` (matching `spec/registration-record.md` §11's `Content digest: not checked, because no file was supplied.`).
  - **L3c:** `untrusted-root` is a raw hyphenated enum token; replace with plain English (`signing authority not trusted under your C2PA trust list`).
  - **L3e:** Raw enum values (`same-bytes`, `bytes-minus-exclusions`, `derived-copy`) and the bare word `divergent` are developer-facing. Map each relation to a short plain-language phrase and render `divergent` as `inconsistent with the supplied cross-reference` (and `unlinked` as `not linked (no cross-reference supplied)`).

#### SF2. Cross-reference source opacity and T-C4 attribution risk (L3e)
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (lines 179–184, 214).
- **Problem:** `crossReference.source` distinguishes `"detached-crossref"` (Stage 1 Option A) from `"c2pa-custom-assertion"` (Stage 2 opt-in Option B, `org.traceweave.registration-link` in `gathered_assertions`), but L3e does not reflect the source. Per T-C4 (line 67), anyone can copy a real registrant's `tw1-` and `statementSha256` into `gathered_assertions` of an unrelated C2PA manifest. When Option B is eventually enabled, printing `Cross-reference ...: consistent` without indicating whether the link came from a local detached cross-reference file or an unattributed assertion inside the C2PA manifest could mislead a reader into assuming the C2PA signer and Traceweave registrant are the same party.
- **Recommendation:** In Stage 1 (Option A + Option C), name the source explicitly (`Detached cross-reference between C2PA manifest and Traceweave registration: ...`). When Stage 2 Option B is later reviewed, add a distinct template that states the link came from an assertion inside the C2PA manifest and does not establish that the C2PA signer is the Traceweave registrant.

#### SF3. Offline C2PA trust-list and revocation snapshot freshness is absent from rendered output
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (lines 165–167, 196, 206–214).
- **Problem:** §3.3 states that Traceweave and C2PA maintain independent revocation freshness dates (`revocationDataAsOf`) and that "Neither freshness date stands in for the other", and the JSON includes `trustSnapshotAsOf` and `revocationDataAsOf`. None of the proposed rendering lines communicates that C2PA verification ran offline against a local snapshot, what date that snapshot reflects, or what happens if no C2PA trust list was configured (`trusted` is always `no`).
- **Recommendation:** Add one concise allow-listed line (or clause on L3a) stating the local C2PA trust-list / revocation snapshot date when present (e.g., `C2PA trust and revocation check: offline against local snapshot as of <YYYY-MM-DDTHH:MM:SSZ>; separate from Traceweave revocation data.`), or `C2PA trust list: none supplied (signer trust not evaluated).` when no C2PA trust list is provided.

#### SF4. Formal REG.4 checker contract missing for Option C templates
- **Location:** [c2pa-interop-design.md §3.3](../drafts/c2pa-interop-design.md#33-option-c--verify-only-dual-receipt-presentation) (line 218) and §4.3 (lines 282–283).
- **Problem:** Compared to the CI.6 rendering review ([ci6-rendering-review.md](ci6-rendering-review.md)), §3.3 does not yet define the checker invariants needed before these templates can join [spec/registration-record.md §11](../../spec/registration-record.md#11-what-a-registration-does-not-show-required-text-f4) and [test-vectors/registration/check_registration.py](../../test-vectors/registration/check_registration.py):
  1. Anchored slot regexes (`^...\Z`, rejecting trailing newlines and free-text injection in `<manifestId>`, `<genTime>`, and hashes).
  2. An explicit rendering context trigger (e.g. `context: "c2pa-dual-receipt"`) so omitting C2PA lines or the fixed coexistence sentence fails closed with `notice-missing` even when a buggy renderer drops the entire C2PA section.
  3. Non-interleaving enforcement: C2PA lines must appear as a separate block after the Traceweave registration lines and three fixed sentences, never interleaved with Traceweave signature or time-source lines.
  4. `claim-wording` is currently enforced only in `research/drafts/c2pa-fixtures/check_fixtures.py` and is not yet in `check_registration.py`'s `CODES` list; it must be added alongside `authorship-claim`, `ordering-claim`, `ai-origin-claim`, `notice-missing`, and `rendering-unlisted-line` when Option C fixtures are introduced.
- **Recommendation:** Specify all four invariants in `c2pa-interop-design.md` §3.3 / §4.3 before writing Option C fixtures and before any PR adds these templates to `spec/registration-record.md` §11.

---

### Non-blocking notes

#### N1. Conditional Traceweave §11 fixed sentences remain required
- Block 1 (line 201) cites all standard Traceweave §11 lines. When the Traceweave registration in a dual receipt is agent-made (§19.5) or CI-bound (CI.6), the corresponding conditional fixed sentence (`AGENT_SENTENCE` or `CI_SENTENCE` in `check_registration.py`) remains mandatory in addition to the three core fixed sentences and the C2PA coexistence sentence. Mentioning this explicitly in §3.3 avoids accidental omission in combined scenarios.

#### N2. T-C8 (`claims.aiUse` vs C2PA `digitalSourceType`) cleanly avoided
- Confirmed positive: Block 3 does **not** render C2PA `c2pa.actions` or IPTC `digitalSourceType` alongside Traceweave's §4.7 `claims.aiUse` lines. This avoids T-C8 conflation (especially for `no-generative-ai`, which has no IPTC URI because IPTC terms assert human creation). Future revisions should explicitly preserve this separation: never merge C2PA `digitalSourceType` into Traceweave `aiUse` lines, and never render either as Traceweave-verified.

#### N3. D3–D11 boundary compliance and `sigTst2.status` granularity
- Confirmed positives against the owner's 2026-12-12 decisions ([ROADMAP.md](../../ROADMAP.md#owner-decisions-2026-12-12-c2pa)):
  - **D3 (`org.traceweave.*`):** No proposed user-facing line exposes `org.traceweave.*` identifiers or URLs.
  - **D4, D5, D6, D9:** No proposed user-facing line exports or references PDQ soft-binding IDs, ISCC sequences, token catalogues/fingerprints, or image regions.
  - **D10 (bounded round-trip wording):** No proposed user-facing line claims lossless round-tripping or C2PA compatibility.
  - **C2PA.3 forbidden words:** None of the forbidden words from [c2pa-mapping.md §7](../drafts/c2pa-mapping.md#7-before-any-compatible-or-interoperable-wording) (`compatible`, `interoperable`, `compliant`, `conformant`, `certified`, `supports C2PA`, `C2PA-ready`, `works with Content Credentials`, C2PA/CR marks) appears in the proposed lines.
- **Minor schema note:** `c2paManifest.sigTst2.status` currently allows only `valid | invalid | untrusted-root | absent`, which collapses `expired`, `revoked`, and `no-revocation-data` into `invalid`. Refining that enum (or documenting the mapping) when Option C fixtures are built will keep offline revocation behavior transparent.

---

## 3. Compliance summary against 2026-12-12 owner boundaries

| Boundary | Requirement | Status in current §3.3 draft |
| --- | --- | --- |
| **C2PA.3** | No premature compatibility claim; no claim of C2PA 2.5 validation while `c2pa-v0.92.2` declares `2.4.0` | Rendered lines clean; paired JSON hardcodes `"c2paVersion": "2.5"` (**B2**) |
| **`registration-record.md` §11** | Three fixed Traceweave sentences unchanged; full non-authorship / non-originality / non-first-creation / non-ownership / non-permission / non-comparison parity | Three Traceweave sentences exact; fixed coexistence sentence omits originality, ownership, permission, time non-comparison, and comparison-outcome separation (**B1**); invalid/untrusted `sigTst2` prints `genTime` (**B3**) |
| **D1 / D7** | C2PA 2.5 pinned for mapping; `c2pa-v0.92.2` declares 2.4.0 (C2PA.1 stays open) | Needs **B2** fix so JSON reports tool-declared validator version |
| **OD-2** | Option A (detached cross-ref) + Option C (read-only side-by-side) first; Option B opt-in later | Mostly aligned; L3e should explicitly distinguish detached cross-ref source (**SF2**) |
| **D3** | `org.traceweave.*` stays local and unpublished | Met (no `org.traceweave.*` identifiers in rendered copy; **N3**) |
| **D4–D6, D9, D11** | Stay "export nothing / no resolver" | D4, D5, D6, D9 clean; D11 leaked via `found-by-soft-binding` in L3e (**B4**) |
| **D8** | Manifest store SHA-256 + URN (decided when serialized) | Acceptable for read-only Option C once labeled `manifest store SHA-256` (**SF1**) and paired with malformed-manifest fallback (**B3**) |
| **D10** | Bounded round-trip wording (not lossless) | Met (no lossless or compatibility claim in rendered copy; **N3**) |
| **Plain-language clarity** | Clear to a first-time reader; no conflation of C2PA signatures/assertions with Traceweave registration/comparison outcomes | Needs **B1**, **B4**, **SF1**, **SF2**, **SF3** |

---

## 4. Proposed revised §3.3 rendering templates (for author adoption)

The following revised templates resolve **B1–B4** and **SF1–SF3** while staying strictly within Stage 1 (Option A + Option C) and `spec/registration-record.md` §11 conventions. They remain **non-normative** until adopted into `c2pa-interop-design.md`, exercised by Option C positive and negative fixtures, and reviewed for REG.4.

1. **Traceweave registration section (unchanged from `spec/registration-record.md` §11):**
   - All applicable standard Traceweave allow-list lines (`Simulated: time evidence is placeholder only.` first if `simulated: true`, 128-bit key prefixes, per-signature bounds, §4.7 `aiUse` lines + `Traceweave did not check this declaration.`, and any witness/CI lines).
   - The three mandatory fixed Traceweave sentences unchanged, plus the §19.5 agent sentence or CI.6 sentence if applicable.

2. **Separate C2PA manifest section (strictly after Traceweave lines; never interleaved):**
   - When `c2paManifest.present` is `true` and `validationState.wellFormed` is `true`:
     - `C2PA manifest <manifestId> (manifest store SHA-256 <first 8 hex>…<last 4 hex>): structure well-formed; signature and hashes <valid/not valid>; signer <trusted/not trusted> under your C2PA trust list.`
       *(Slot grammar: `<manifestId>` matches `urn:(c2pa|uuid):[A-Za-z0-9._:-]+`; `<first 8 hex>…<last 4 hex>` matches `[0-9a-f]{8}…[0-9a-f]{4}`.)*
     - `C2PA trust and revocation check: offline against local snapshot as of <YYYY-MM-DDTHH:MM:SSZ>; separate from Traceweave revocation data.` *(or `C2PA trust list: none supplied (signer trust not evaluated).` when no local C2PA trust list is supplied.)*
     - `C2PA file hash (hard binding): <matches exact file bytes (sidecar, no exclusions) / matches file bytes outside embedded C2PA manifest / matches normalized text (not raw file bytes) / does not match the file you supplied / not checked, because no file was supplied>.`
     - `C2PA signing-claim time-stamp (sigTst2): valid (<YYYY-MM-DDTHH:MM:SSZ>); separate from Traceweave time evidence and not a creation time.` *(when `sigTst2.status == "valid"`)*
     - `C2PA signing-claim time-stamp (sigTst2): signing authority not trusted under your C2PA trust list; not counted and separate from Traceweave time evidence.` *(when `sigTst2.status == "untrusted-root"`)*
     - `C2PA signing-claim time-stamp (sigTst2): invalid; not counted and separate from Traceweave time evidence.` *(when `sigTst2.status == "invalid"`)*
     - `C2PA signing-claim time-stamp (sigTst2): absent.` *(when `sigTst2.present == false`)*
   - When `c2paManifest.present` is `true` and `validationState.wellFormed` is `false`:
     - `C2PA manifest (manifest store SHA-256 <first 8 hex>…<last 4 hex>): malformed or unreadable; not verified.`
   - When `c2paManifest.present` is `false`:
     - `C2PA manifest: none present.`
   - Cross-reference line (Stage 1 Option A, always shown):
     - `Detached cross-reference between C2PA manifest and Traceweave registration: consistent (exact same file bytes).` *(for `same-bytes`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: consistent (file bytes outside embedded C2PA manifest).` *(for `bytes-minus-exclusions`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: consistent (declared derived copy; file bytes differ).` *(for `derived-copy`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: inconsistent with the supplied cross-reference.` *(for `divergent`)*
     - `Detached cross-reference between C2PA manifest and Traceweave registration: none supplied.` *(for `unlinked`)*

3. **Mandatory fixed coexistence notice (required whenever any C2PA line is shown or `context` is `"c2pa-dual-receipt"`; omission rejected as `notice-missing`):**
   > C2PA manifest verification and Traceweave registration verification use separate trust policies; neither establishes the other, and neither is a Traceweave content-comparison result.
   > A C2PA manifest records only what its signer asserted; neither a C2PA manifest nor a Traceweave registration shows who created the content, that it is original, that anyone was first to create it, who owns it, or that its use is permitted, and comparing their times does not show which was made first.

---

## 5. Next steps (outside this PR)

1. Update [research/drafts/c2pa-interop-design.md](../drafts/c2pa-interop-design.md) §3.3 and §4.3 to resolve **B1–B4** and **SF1–SF4**.
2. Once `c2pa-rs` `c2pa-v0.92.2` is built offline in its heavy-job queue slot (job 6) and Option C fixtures are created, re-verify the final templates with a non-author REG.4 rendering check (0 unlisted lines, `notice-missing` on omitted coexistence notice, `claim-wording` on forbidden compatibility words, and `validatorSpecVersion` matching the pinned tool).
