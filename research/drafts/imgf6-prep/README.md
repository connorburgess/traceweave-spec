# IMGF.6 preparation artifacts (unapproved draft)

> **Status: unapproved preparation artifact for owner sign-off. Zero real images have been downloaded, zero archive metadata has been queried, and zero reference binaries have been built.**

This directory holds non-normative preparation artifacts for **Step 1** and **owner sign-off** under [image-evaluation-protocol.md](../image-evaluation-protocol.md) (`imgf6-eval-draft-3`), following the owner decisions D1–D7 recorded on 2026-12-12 and the reviewed Step 0 delegate rulings R1–R4 recorded the same day.

These files are **not part of the protocol**. They change nothing in `spec/`, `schemas/`, `profiles/`, `test-vectors/`, `ROADMAP.md`, or `research/work-queue.md`, and they close no gate. Where anything here and [image-evaluation-protocol.md](../image-evaluation-protocol.md) differ, the protocol governs.

## Contents

- [`image-record-list.schema.json`](image-record-list.schema.json): strict Draft 2020-12 JSON Schema for the Step 1 S1 (CC0 / public-domain) candidate image-record list (`2,000` held-out catalogue + `2,000` held-out negative target, `1/100` per-query false-alarm budget). Validates archive provenance, allowlisted S1 licences (`CC0-1.0` and Commons US-PD `PDM-1.0` only), normalized creator/group keys, closed stratum and rule bindings, `JPEG`/`PNG`-only format enforcement (rejecting WebP per D4(a)), and deterministic ordering/split pins.
- [`owner-signoff-checklist.md`](owner-signoff-checklist.md): concise sign-off packet summarizing the three S1 source archives, the deterministic metadata-only sampling and verification recipe, the D3 reference-arithmetic pinning checklist (no builds performed here), the §14 open question on whether an undersized S1 pool opens the S2 fallback, and the open reproducer and alarm-audit labeller slots.

## Position in the IMGF.6 sequence

Per [image-evaluation-protocol.md](../image-evaluation-protocol.md) §2 and §14:

1. **Completed:** Owner decisions D1–D7 (2026-12-12); Step 0 rulings R1–R4 reviewed, revised, and accepted (2026-12-12).
2. **Remaining to finish Step 0:** Compute and commit the §3–§4 **selection-rules digest** in `image-evaluation-protocol.md` (currently all zeros).
3. **Remaining for Step 1 (metadata only, no image downloads):** Commit `eval/imgf6/stratum-map.tsv` and a reviewed `verify_image_manifest.py` (with synthetic-fixture unit tests) in the implementation repository; generate the S1 candidate record list from pinned metadata snapshots; validate it against `image-record-list.schema.json` and `verify_image_manifest.py`; present the list and verification report for the **owner's second sign-off**.
4. **Gated on owner's second sign-off (Step 2+):** Download approved image bytes into `~/traceweave-eval-imgf6` (outside every repository, never synced). Decode-only eligibility, timing pilot, tuning, and held-out runs execute sequentially as single heavy jobs (D7).
5. **Remaining before Step 7 freeze (`freeze.json`):** Owner names the independent reproducer (§13) and the post-verdict alarm-audit labeller (§12a).
