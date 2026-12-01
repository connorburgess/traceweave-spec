# Registration record fixtures, draft-5

These fixtures belong to the [registration record specification](../../spec/registration-record.md), draft-5 (promoted 2026-11-25 from `research/drafts/registration-fixtures/`), and are wired into `tools/validate.py`.

**What these are not.**
- No external time-stamping authority, calendar, transparency log or witness produced any of them. **No external service was contacted.**
- **Placeholder evidence** says so in its `notice` and `token`, and its times, anchors and certificate dates are written by the producer and accepted as given. So placeholder fixtures do **not** test that a verifier computes anchors (S10).
- The **real-format vectors** in `real-format/` were made locally by `make_real_vectors.py` with the local `openssl` (version in `MANIFEST.json`) and header chains mined locally at regtest difficulty (the honest one, an unrelated one, and a fork on the same first header). Their anchors are test-only and **must never be trusted**. The private keys existed only in a temporary directory during that run.
- The Ed25519 keys (creator, co-signer, successor, witness, thief) and nonces are public test-only values derived from fixed labels in `build_fixtures.py`. Never use them for anything real.
- The catalogue nonce is the public synthetic nonce of `test-vectors/commitment.json`. Core forbids reusing it in production; it is reused here only so the opening can be rechecked.
- Provenance commits are all zeros, as in `example-report.json`.

A fixture registers nothing and proves nothing.

## Files

| Path | Kind | Content |
| --- | --- | --- |
| `fixtures/a2a-card-hosted-witness.json` | a2a-agent-card | Illustrative A2A 1.0 Agent Card for a hosted witness (architecture b). Checked against the a2a.proto field lists only. |
| `fixtures/a2a-card-local-registrar.json` | a2a-agent-card | Illustrative A2A 1.0 Agent Card for a local registrar on loopback (architecture a). |
| `fixtures/a2a-request-witness.json` | a2a-request | SendMessageRequest to the witness: one data part with the signature digest. |
| `fixtures/a2a-task-witness.json` | a2a-task | Completed task: one artifact holding the signed witness statement and the witness's RFC 3161 placeholder. |
| `fixtures/bundle-64-signatures.json` | bundle | Design 10 step 1: an envelope with 64 signatures by 64 keys, the most accepted. |
| `fixtures/bundle-64-witnesses.json` | bundle | Design 10 step 1: 63 witness evidences, the first holding one more in its witness bundle: 64 in all, the most accepted. |
| `fixtures/bundle-ai-use-generated.json` | bundle | A registration carrying the registrant's own AI-use declaration: {'declared': 'generated', 'tool': 'ExampleModel-4.2'}. |
| `fixtures/bundle-ai-use-modified.json` | bundle | A registration carrying the registrant's own AI-use declaration: {'declared': 'modified'}. |
| `fixtures/bundle-ai-use-no-generative-ai.json` | bundle | A registration carrying the registrant's own AI-use declaration: {'declared': 'no-generative-ai'}. |
| `fixtures/bundle-cosigned.json` | bundle | The same statement later co-signed by a second key; evidence covers signature 0 only. |
| `fixtures/bundle-real.json` | bundle | Real-format evidence: a token from a local test-only TSA and an OpenTimestamps proof against a locally mined header file. |
| `fixtures/bundle-renewed.json` | bundle | bundle-three-roots plus a renewal token (TSA B, 2030) over TSA A's token bytes. |
| `fixtures/bundle-second-work.json` | bundle | A second registration by the same registrant, fresh nonce. |
| `fixtures/bundle-three-roots.json` | bundle | Signed statement with placeholders from three independent roots (TSA A, TSA B, Bitcoin) and a Rekor v2 entry (no time). |
| `fixtures/bundle-url-safe.json` | bundle | Payload and signature in URL-safe base64; DSSE verifiers MUST accept either (S7). |
| `fixtures/evidence-opentimestamps-complete.json` | evidence | Upgraded OpenTimestamps proof placeholder. |
| `fixtures/evidence-opentimestamps-pending.json` | evidence | OpenTimestamps proof before upgrade: no time. |
| `fixtures/evidence-real-opentimestamps-pending.json` | evidence | Real-format pending OpenTimestamps proof (calendar attestation only). |
| `fixtures/evidence-real-opentimestamps.json` | evidence | Real-format OpenTimestamps proof, attested at height 4 of the synthetic chain. |
| `fixtures/evidence-real-rfc3161.json` | evidence | Real RFC 3161 TimeStampResp from the local test TSA, with its request. |
| `fixtures/evidence-rekor-v2.json` | evidence | Rekor v2 inclusion placeholder; no time of its own. |
| `fixtures/evidence-renewal.json` | evidence | Renewal: an RFC 3161 placeholder whose target is the token bytes of evidence 0. |
| `fixtures/evidence-rfc3161-no-accuracy.json` | evidence | RFC 3161 placeholder without accuracy; the verifier's policy supplies it. |
| `fixtures/evidence-rfc3161.json` | evidence | RFC 3161 placeholder over the raw bytes of signature 0. |
| `fixtures/evidence-witness.json` | evidence | A hosted witness's statement as evidence; its bound comes from its own TSA token. |
| `fixtures/key-event-compromise-early.json` | key-event | Compromise claimed from a date long before it was reported. |
| `fixtures/key-event-compromise-recent.json` | key-event | Compromise reported two days after the claimed start. |
| `fixtures/key-event-rotation.json` | key-event | The key names its successor; time-stamped like a registration. |
| `fixtures/mcp-tool-register.json` | mcp-tool | Illustrative MCP 2026-07-28 Tool for the local route. |
| `fixtures/registration-set.json` | registration-set | Two registrations by one producer: nonces differ. |
| `fixtures/rendering-agent.json` | rendering | User-facing text for a registration made through an agent, with a hosted witness: its "Witnessed:" line follows the time lines. |
| `fixtures/rendering-ai-use-absent.json` | rendering | No claim: the optional absent sentence; never shown as "no AI". |
| `fixtures/rendering-ai-use-generated.json` | rendering | The fixed declaration sentence and the fixed not-checked sentence. |
| `fixtures/rendering-ai-use-modified.json` | rendering | The fixed declaration sentence and the fixed not-checked sentence. |
| `fixtures/rendering-ai-use-no-generative-ai.json` | rendering | The fixed declaration sentence and the fixed not-checked sentence. |
| `fixtures/rendering-cosigned.json` | rendering | Text for the co-signed bundle: a bound sentence only for the key that has one. |
| `fixtures/rendering-no-claimed-time.json` | rendering | Text for a registration without a claimed creation time: no "Creation time claimed" line. |
| `fixtures/rendering.json` | rendering | User-facing text built only from the allowed templates. |
| `fixtures/report-link.json` | report-link | Links the committed example comparison report to the registration, without changing the report. |
| `fixtures/result-equivalence-e1.json` | result-equivalence | E1: the same events with 0, 1 and 2 extra rejected events give byte-identical outcomes for the common events. |
| `fixtures/statement.json` | statement | The registration statement (in-toto Statement v1) before signing. |
| `fixtures/text-reference-cosigned.json` | text-reference | The reference of fixtures/bundle-cosigned.json: tw1- + 130 bits of statementSha256 + a Luhn mod 32 check character. |
| `fixtures/text-reference-second-work.json` | text-reference | The reference of fixtures/bundle-second-work.json: tw1- + 130 bits of statementSha256 + a Luhn mod 32 check character. |
| `fixtures/text-reference-three-roots.json` | text-reference | The reference of fixtures/bundle-three-roots.json: tw1- + 130 bits of statementSha256 + a Luhn mod 32 check character. |
| `fixtures/verification-result-256-time-evidences.json` | verification-result | Design 10 step 1: 256 time evidences, counting the one in the witness bundle, the most accepted. |
| `fixtures/verification-result-64-signatures.json` | verification-result | Not simulated: 64 valid signatures, the creator's trusted; no time evidence, so nothing is a placeholder. |
| `fixtures/verification-result-64-witnesses.json` | verification-result | Simulated: 64 witness evidences (one nested); each counts through witness key and TSA A. |
| `fixtures/verification-result-ai-use-generated.json` | verification-result | The declaration is echoed as declared and not checked; trust and time are unchanged. |
| `fixtures/verification-result-ai-use-modified.json` | verification-result | The declaration is echoed as declared and not checked; trust and time are unchanged. |
| `fixtures/verification-result-ai-use-no-generative-ai.json` | verification-result | The declaration is echoed as declared and not checked; trust and time are unchanged. |
| `fixtures/verification-result-chain-same-time.json` | verification-result | Enumeration finding: trust flows only through a rotation proved strictly after its signer became trusted. |
| `fixtures/verification-result-claim-trusted-only.json` | verification-result | The claimed time is compared only with trusted signatures (S11): `claimed-only`. |
| `fixtures/verification-result-claims-empty.json` | verification-result | Design 4: the statement has an empty claims object, so no claimed creation time. |
| `fixtures/verification-result-compromise-early.json` | verification-result | An early-dated claim is clamped to the look-back window: `trusted`. |
| `fixtures/verification-result-compromise-recent.json` | verification-result | Bound between the claimed start and the event's proved time: `disputed`. |
| `fixtures/verification-result-content-kind-other.json` | verification-result | Design 4: the statement has a contentKind outside the four examples; contentKind is a string the registrant chooses, and its value is not checked. |
| `fixtures/verification-result-cosigned.json` | verification-result | Per-signature bounds: the co-signer gets none. |
| `fixtures/verification-result-e1-extra-1.json` | verification-result | E1 with one extra rejected event: same outcomes. |
| `fixtures/verification-result-e1-extra-2.json` | verification-result | E1 with two extra rejected events: same outcomes. |
| `fixtures/verification-result-e1-second-level.json` | verification-result | E1 one level down: the second successor's report about the first successor does not dispute its own appointment. |
| `fixtures/verification-result-e1-twin-rotation.json` | verification-result | Draft-5 review note: twin statements of one appointment at the same time are one appointment; the successor's report disputes neither. |
| `fixtures/verification-result-e1.json` | verification-result | E1: a successor's compromise report never disputes its own appointment; the successor stays trusted. |
| `fixtures/verification-result-event-invalid-signature.json` | verification-result | Design 10 step 3: the key event's signature does not verify, so it is `invalid-signature` with `provedAt` null, though its time evidence is well formed; the signer stays trusted. |
| `fixtures/verification-result-event-order-a.json` | verification-result | B2: retirement listed before the rotation it relies on; identical result to order b. |
| `fixtures/verification-result-event-order-b.json` | verification-result | B2: the same two events in the other order; identical result to order a. |
| `fixtures/verification-result-event-unauthorized.json` | verification-result | An event signed by another key is `ignored-unauthorized`. |
| `fixtures/verification-result-expired.json` | verification-result | Verified in 2032, after both TSA certificates expired, with no renewal: two tokens `expired-unrenewed`. |
| `fixtures/verification-result-key-event-real-unlisted-root-unread.json` | verification-result | Design 10 step 1: the key event's real proof is under a root the policy does not list, so it is `untrusted-root` and never read, and version 2 (which would be evidence-shape) is not seen; the event is applied with the placeholders' bound. |
| `fixtures/verification-result-key-event-stripped-copy-no-quorum.json` | verification-result | Design 8 and 10 step 3: the stripped (unknown-key) copy with early evidence alongside a verifying copy with only one source (no quorum). The stripped copy lends no proved time, so the event is ignored-no-proved-time with provedAt null and the signer stays trusted. |
| `fixtures/verification-result-key-event-stripped-copy.json` | verification-result | Design 8 and 10 step 3: one signed retirement supplied as a stripped (unknown-key) copy with early evidence (2026-11-22) and a verifying copy with later evidence (2026-12-01). The stripped copy gives no proved time, so the event is applied at 2026-12-01T03:00:00Z and the signer stays trusted. |
| `fixtures/verification-result-late-compromise-claim.json` | verification-result | D2: a compromise claim filed after the look-back window cannot dispute the honest rotation. |
| `fixtures/verification-result-late-second-rotation.json` | verification-result | D2: a second rotation of an already-rotated key is `ignored-superseded`; the honest successor stays trusted. |
| `fixtures/verification-result-no-accuracy-expired.json` | verification-result | Verified in 2032 after both TSA certificates expired, with no renewal, and TSA B has neither token nor policy accuracy: missing accuracy is checked before expiry, so TSA B is `unsupported` while TSA A is `expired-unrenewed`. |
| `fixtures/verification-result-no-accuracy.json` | verification-result | TSA B's token has no accuracy and the policy gives none: `unsupported`. |
| `fixtures/verification-result-no-claimed-time.json` | verification-result | Design 10 step 11: the statement has no claims.createdAt, so claimedCreatedAt is `absent` with value and comparedWith null. |
| `fixtures/verification-result-no-public-keys.json` | verification-result | Design 10 steps 2 and 10: the bundle lists no public keys. The signature is `unknown-key`, its signer is not evaluated, and it keeps its time bounds: the evidence bounds the signature bytes, whoever made them. |
| `fixtures/verification-result-no-revocation-data.json` | verification-result | No revocation data for TSA A: its token cannot be judged offline (S3). |
| `fixtures/verification-result-ots-4096-steps.json` | verification-result | Limit: 4,093 forked unknown attestations, then append, SHA-256 and a Bitcoin attestation at height 6: 4,096 operations plus attestations. OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:32:00Z. |
| `fixtures/verification-result-ots-above-checkpoint-beside-valid.json` | verification-result | An attestation at height 14 (above the checkpoint) beside a valid one at height 4. OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-ots-above-checkpoint.json` | verification-result | One attestation at height 14, in the header file but above the checkpoint. OpenTimestamps outcome `insufficient-confirmations`. |
| `fixtures/verification-result-ots-above-header-file.json` | verification-result | One attestation at height 40, beyond the header file. OpenTimestamps outcome `insufficient-confirmations`. |
| `fixtures/verification-result-ots-all-shallow.json` | verification-result | Two Bitcoin attestations, heights 10 and 9, both too recent. OpenTimestamps outcome `insufficient-confirmations`. |
| `fixtures/verification-result-ots-at-minimum-depth.json` | verification-result | One attestation at height 6, exactly checkpoint.height - minConfirmations. OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:32:00Z. |
| `fixtures/verification-result-ots-deep-then-shallow.json` | verification-result | Two Bitcoin attestations: height 4 (deep enough) first, then height 10 (too recent). OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-ots-duplicate-height-one-wrong.json` | verification-result | Two attestations at height 4, one with another branch's commitment (wrong Merkle root). OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-ots-duplicate-height.json` | verification-result | The same attestation at height 4 twice. OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-ots-earliest-time-reversed.json` | verification-result | The same two qualifying attestations in the other order, 5 then 3. OpenTimestamps outcome `valid`, notAfter 2026-11-23T12:57:00Z. |
| `fixtures/verification-result-ots-earliest-time.json` | verification-result | Two qualifying attestations, heights 3 and 5; header 5 is timed earlier, so it sets the bound. OpenTimestamps outcome `valid`, notAfter 2026-11-23T12:57:00Z. |
| `fixtures/verification-result-ots-message-4096-bytes.json` | verification-result | Limit: an append that makes the message exactly 4,096 bytes, attested at height 2. OpenTimestamps outcome `valid`, notAfter 2026-11-23T12:52:00Z. |
| `fixtures/verification-result-ots-nbits-exponent-2.json` | verification-result | Header 2 has nBits 0x02008000 (exponent 2: the mantissa is shifted right, target 0x80); proof of work fails. OpenTimestamps outcome `invalid`. |
| `fixtures/verification-result-ots-nbits-exponent-32.json` | verification-result | Header 2 has nBits 0x2000ffff (exponent 32) and meets that target; the attestation at height 4 is valid. OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-ots-nbits-exponent-33.json` | verification-result | Header 2 has nBits 0x2100ffff (exponent 33, above 32); the target is invalid and proof of work fails. OpenTimestamps outcome `invalid`. |
| `fixtures/verification-result-ots-nbits-sign-bit.json` | verification-result | Header 2 has nBits 0x20800000 (sign bit set) and a hash an unchecked decoder accepts; proof of work fails, so the attestation at height 4 is invalid. OpenTimestamps outcome `invalid`. |
| `fixtures/verification-result-ots-one-short.json` | verification-result | One attestation at height 7, one block short of minConfirmations. OpenTimestamps outcome `insufficient-confirmations`. |
| `fixtures/verification-result-ots-path-256-operations.json` | verification-result | Limit: a path of exactly 256 operations (append, then 255 SHA-256) to an attestation at height 1. OpenTimestamps outcome `valid`, notAfter 2026-11-23T12:42:00Z. |
| `fixtures/verification-result-ots-shallow-then-deep.json` | verification-result | Two Bitcoin attestations: height 10 (too recent) first, then height 4 (deep enough). OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-ots-shallow-wrong-merkle.json` | verification-result | One attestation at height 10 (too recent) whose commitment is that of height 9: the Merkle root is checked first. OpenTimestamps outcome `invalid`. |
| `fixtures/verification-result-ots-valid-then-wrong-merkle.json` | verification-result | A valid attestation at height 4, then one naming height 3 for the commitment of height 4 (wrong Merkle root). OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-ots-wrong-merkle-beside-shallow.json` | verification-result | A wrong-Merkle attestation at height 3 beside a correct one at height 10 (too recent). OpenTimestamps outcome `insufficient-confirmations`. |
| `fixtures/verification-result-ots-wrong-merkle-then-valid.json` | verification-result | An attestation naming height 3 for the commitment of height 4 (wrong Merkle root), then a valid one at height 4. OpenTimestamps outcome `valid`, notAfter 2026-11-23T13:12:00Z. |
| `fixtures/verification-result-placeholder-bound-past-9999-not-simulated.json` | verification-result | Design 6.2 step 11: without a simulated result no placeholder bound is computed, so a placeholder whose bound would pass 9999-12-31T23:59:59Z is `placeholder`, not refused. |
| `fixtures/verification-result-placeholder-expired-not-simulated.json` | verification-result | Design 10 step 9, V = 2032 and no simulated result: both TSA placeholders' certificates have expired without renewal, so they are `expired-unrenewed`, not `placeholder`; the Bitcoin and log placeholders are `placeholder`. |
| `fixtures/verification-result-placeholder-free-strings.json` | verification-result | Design 6.2: a placeholder's nonces, policyOid and certificate digest are strings compared as written; the nonces match, and policyOid x is not listed, so the outcome is `wrong-policy`. |
| `fixtures/verification-result-placeholder-notice-prefix.json` | verification-result | Design 6.2: a placeholder's notice need only start with PLACEHOLDER, as its token must. |
| `fixtures/verification-result-placeholder-policy-oid-string.json` | verification-result | Simulated: a placeholder policyOid 1.40.5 (not a canonical OID) listed verbatim in the policy still matches, because placeholder policy OIDs are compared as strings. |
| `fixtures/verification-result-policy-no-recovery-keys.json` | verification-result | Design 10: the policy has no recoveryKeys, which is optional. |
| `fixtures/verification-result-policy-no-revocation-data.json` | verification-result | Design 10: the policy has no revocationData, which is optional: every TSA token is `no-revocation-data`. |
| `fixtures/verification-result-policy-policy-oids-not-list.json` | verification-result | Design 10: the policy lists TSA A's policyOids as a number, which lists nothing, so TSA A's token is `wrong-policy`. |
| `fixtures/verification-result-policy-revocations-missing.json` | verification-result | Design 10: the policy has a revocationData entry with no revocations, which then holds none. |
| `fixtures/verification-result-policy-revocations-not-list.json` | verification-result | Design 10: the policy has a revocationData entry whose revocations is a number, which then holds none. |
| `fixtures/verification-result-public-key-other-keyid.json` | verification-result | Design 10 steps 2 and 10: the bundle's key is listed under a keyid that is not its own hint, so the signature's keyid names no key. The signature is `unknown-key`, its signer is not evaluated, and it keeps its time bounds: the evidence bounds the signature bytes, whoever made them. |
| `fixtures/verification-result-real-32-certificates.json` | verification-result | Design 6.2 step 6: 32 entries in the certificates field, the most accepted, all well-formed; repeats count as entries. The token is valid. |
| `fixtures/verification-result-real-accuracy-at-9999.json` | verification-result | Design 6.2 step 11: the token's accuracy puts notAfter exactly at 9999-12-31T23:59:59Z, the latest accepted; the token is valid. |
| `fixtures/verification-result-real-checkpoint-height-max.json` | verification-result | Policy bound: Checkpoint height 2^53 - 1, the largest accepted; it is not in the header file. OpenTimestamps outcome `invalid`. |
| `fixtures/verification-result-real-decoy-first.json` | verification-result | A valid token under an intermediate, with a decoy certificate of the same name inserted first; path building backtracks and the token is valid. |
| `fixtures/verification-result-real-decoy-year-0000.json` | verification-result | Design 6.2 step 6: a decoy certificate placed first has notBefore 0000-01-01T00:00:00Z as a GeneralizedTime. Year 0 is a valid date in the proleptic Gregorian calendar, so the decoy is well-formed and the token is valid. |
| `fixtures/verification-result-real-ecdsa.json` | verification-result | D7: a valid token from an ECDSA TSA; this checker reports it `unsupported`, never as a forgery. |
| `fixtures/verification-result-real-expired-intermediate.json` | verification-result | D4: TSA certificate under an intermediate that expired in 2021. Outcome `path-invalid`. |
| `fixtures/verification-result-real-fractional-high.json` | verification-result | Design 6.2 step 11: genTime 2026-11-30T16:01:14.52Z plus accuracy 0.6 s, rounded up once: notAfter 2026-11-30T16:01:16Z; genTime fraction above 0.4 s, so genTime + 600 ms crosses the next second: adding whole seconds and rounding up once for any fraction would give one second less. |
| `fixtures/verification-result-real-fractional-long.json` | verification-result | Design 6.2 step 11: genTime 2026-11-30T16:01:14.4000000001Z plus accuracy 0.6 s, rounded up once: notAfter 2026-11-30T16:01:16Z; a ten-digit genTime fraction, 0.4000000001 s, so genTime + 600 ms passes the next second by 10^-10 s: cutting the fraction to nine digits before rounding would give one second less. |
| `fixtures/verification-result-real-fractional-low.json` | verification-result | Design 6.2 step 11: genTime 2026-11-30T16:01:15.016Z plus accuracy 0.6 s, rounded up once: notAfter 2026-11-30T16:01:16Z; genTime fraction at most 0.4 s, so genTime + 600 ms stays within the next second: rounding each part up separately would give one second more. |
| `fixtures/verification-result-real-issued-by-end-entity.json` | verification-result | D4: TSA certificate issued by an end-entity (CA:FALSE) certificate. Outcome `path-invalid`. |
| `fixtures/verification-result-real-key-event-placeholder-copy.json` | verification-result | Design 10: a bundle with only real evidence, and one signed retirement supplied twice: first with only a real proof under an unlisted root, then with placeholder evidence under roots the policy does not list. Neither copy has a proved time, so they are one event; placeholder evidence was read, so the result is simulated. |
| `fixtures/verification-result-real-key-event-placeholder.json` | verification-result | Design 10: a bundle with only real evidence, and a key event whose evidence is placeholder only. Placeholder evidence was read, so the result is simulated. |
| `fixtures/verification-result-real-min-confirmations-max.json` | verification-result | Policy bound: minConfirmations 2^53 - 1, the largest accepted; no height qualifies. OpenTimestamps outcome `insufficient-confirmations`. |
| `fixtures/verification-result-real-nesting-at-limit.json` | verification-result | Design 6.2 strict DER: an unsigned attribute holds 55 nested SEQUENCEs, so the innermost NULL is exactly 64 levels below the outermost element; the token is valid. |
| `fixtures/verification-result-real-notice-free.json` | verification-result | Design 6.2: a real evidence's notice is any string and is not interpreted, so the token is valid. |
| `fixtures/verification-result-real-ots-version-long.json` | verification-result | Design 6.2: an OpenTimestamps proof's version is a varuint, read in any of its encodings; 81 00 is 1, and the proof is valid. |
| `fixtures/verification-result-real-path-lookalike-1024-first.json` | verification-result | Design 6.2 step 6: a look-alike of Int One with a 1,024-bit key, placed before the real Int One; the valid path through Int One is found. Outcome `valid`. |
| `fixtures/verification-result-real-path-lookalike-1024-last.json` | verification-result | Design 6.2 step 6: a look-alike of Int One with a 1,024-bit key, placed after the real Int One; the token is valid. Outcome `valid`. |
| `fixtures/verification-result-real-path-lookalike-exponent-first.json` | verification-result | Design 6.2 step 6: a look-alike of Int One with exponent 2^32 + 1, placed before the real Int One; the valid path through Int One is found. Outcome `valid`. |
| `fixtures/verification-result-real-path-lookalike-exponent-last.json` | verification-result | Design 6.2 step 6: a look-alike of Int One with exponent 2^32 + 1, placed after the real Int One; the token is valid. Outcome `valid`. |
| `fixtures/verification-result-real-path-orphan-sha384.json` | verification-result | Design 6.2 step 6: the TSA certificate is signed with sha384WithRSAEncryption by a CA that is neither in the certificates field nor the pinned root; no certificate is named as its issuer, so no link is reached and the outcome is `path-invalid`, not `unsupported`. Outcome `path-invalid`. |
| `fixtures/verification-result-real-path-revoked-beside-unsupported.json` | verification-result | Design 6.2 step 6: Int One is revoked without a reasonCode and its only other copy has a 1,024-bit key; the valid path through the revoked Int One comes before `unsupported`, and step 9 makes the outcome `revoked`. Outcome `revoked`. |
| `fixtures/verification-result-real-path-revoked-reissued-after.json` | verification-result | Design 6.2 step 6: Int One is revoked without a reasonCode, and a re-issued copy (same name and key) follows it; the path through the copy is valid with no revoked certificate, so the token is valid. Outcome `valid`. |
| `fixtures/verification-result-real-path-revoked-reissued-before.json` | verification-result | Design 6.2 step 6: Int One is revoked without a reasonCode, and a re-issued copy (same name and key) comes before it; the token is valid. Outcome `valid`. |
| `fixtures/verification-result-real-path-root-revoked.json` | verification-result | Design 6.2 step 6: the policy revokes the pinned root certificate itself, without a reasonCode; it is on every path, so the outcome is `revoked`. Outcome `revoked`. |
| `fixtures/verification-result-real-path-unsupported-only.json` | verification-result | Design 6.2 step 6: the only certificate named Int One has a 1,024-bit key, so no valid path exists and an unsupported link was reached; outcome `unsupported`. Outcome `unsupported`. |
| `fixtures/verification-result-real-policy-large-arc.json` | verification-result | Design 6.2: TSTInfo.policy 2.25.329800735698586629295641978511506172918 has a 128-bit arc; it is well-formed and matches the policy's entry by DER bytes, so the token is valid. |
| `fixtures/verification-result-real-policy-no-checkpoint.json` | verification-result | Design 6.3: the Bitcoin root names no checkpoint; the policy is accepted and the proof is `unsupported`. |
| `fixtures/verification-result-real-policy-no-min-confirmations.json` | verification-result | Design 6.3: the Bitcoin root names no minConfirmations, which then is 1; the proof is valid. |
| `fixtures/verification-result-real-policy-oid-1024-chars.json` | verification-result | Design 6.2 step 7: the token's policy is 2.999.<ones> of 1,024 characters, and the policy lists exactly that OID, the longest accepted; the token is valid. |
| `fixtures/verification-result-real-policy-oid-1025-chars.json` | verification-result | Design 6.2 step 7: the token's policy is 2.999.<ones> of 1,025 characters, and the policy lists exactly that OID, one character past the limit, so the entry is not canonical and never matches; outcome `wrong-policy`. |
| `fixtures/verification-result-real-policy-oid-not-canonical.json` | verification-result | Design 6.2 step 7: policy OIDs are matched by DER bytes, and configured strings that are not canonical OIDs (2.999.01, 2.999.1.0., 02.999.1) never match the token's 2.999.1; outcome `wrong-policy`. |
| `fixtures/verification-result-real-quorum-max.json` | verification-result | Policy bound: quorum 2^53 - 1, the largest accepted; two independent roots do not meet it. |
| `fixtures/verification-result-real-request-extension-contents-unread.json` | verification-result | Design 6.2 RFC 3161 requests: the request has an extension SEQUENCE whose contents, FF FF, are not a DER element. Extensions are read only as a list of SEQUENCEs, so the token is valid. |
| `fixtures/verification-result-real-request-extension-deep.json` | verification-result | Design 6.2 RFC 3161 requests: the request has an extension of 100,000 nested SEQUENCEs around a NULL (about 0.5 MB). Extensions are read only as a list of SEQUENCEs, so the token is valid. |
| `fixtures/verification-result-real-request-fields.json` | verification-result | Design 6.2 RFC 3161 requests: reqPolicy 2.25.<128-bit arc> is checked for structure only, and absent hash AlgorithmIdentifier parameters are accepted; the token is valid. |
| `fixtures/verification-result-real-root-kind-other-file-unread.json` | verification-result | Design 6.3 and 10 step 1: the TSA evidence's root names kind x, so it names no root the policy lists and is `untrusted-root`; the rootCertificate file of the listed root with its anchor does not exist and is never read. |
| `fixtures/verification-result-real-signer-key-2047-bits.json` | verification-result | Design 6.2 (D7): the signer certificate's RSA key has a 2,047-bit modulus, one bit short of the range, so the token's signature is not checked and the outcome is `unsupported`. |
| `fixtures/verification-result-real-signer-key-8193-bits.json` | verification-result | Design 6.2 (D7): the signer certificate's RSA key has an 8,193-bit modulus, one bit past the range, so the token's signature is not checked and the outcome is `unsupported`. |
| `fixtures/verification-result-real-signer-key-exponent-2-32-plus-1.json` | verification-result | Design 6.2 (D7): the signer certificate's RSA key has the exponent 2^32 + 1, past the range, so the token's signature is not checked and the outcome is `unsupported`. |
| `fixtures/verification-result-real-signer-key-exponent-even.json` | verification-result | Design 6.2 (D7): the signer certificate's RSA key has the even exponent 65,536, so the token's signature is not checked and the outcome is `unsupported`. |
| `fixtures/verification-result-real-signer-lookalike-first.json` | verification-result | Design 6.2 step 3: a copy of the TSA certificate with its last signature byte flipped, placed first. It has the SignerInfo's issuer and serial but not the hash the ESSCertID binds, so the real certificate is the signer and the token is valid. |
| `fixtures/verification-result-real-signer-wide-arc-dn.json` | verification-result | Design 6.2 step 6: the TSA certificate's subject DN has an attribute of type 2.25.<128-bit arc>. DN attribute types are compared as bytes and never decoded, so the certificate is read and the token is valid. |
| `fixtures/verification-result-real-unlisted-root-unread.json` | verification-result | Design 10 step 1: an evidence whose root the policy does not list is `untrusted-root`, and its proof is never read, so version 2 (which would be evidence-shape) is not seen. |
| `fixtures/verification-result-real-unsigned-attribute.json` | verification-result | Design 6.2 strict DER: a well-formed unsigned attribute (BOOLEAN FF) changes nothing; the token is valid. |
| `fixtures/verification-result-real-unused-root-missing-file.json` | verification-result | Design 10 step 1: the policy lists a further TSA root whose rootCertificate file does not exist; no evidence uses it, so it is never read and both evidences are valid. |
| `fixtures/verification-result-real.json` | verification-result | Not simulated: both real-format evidences verify; anchors computed from the pinned root certificate and header file. |
| `fixtures/verification-result-recovery-key.json` | verification-result | RD18: after the thief's rotation is disputed, the owner's recovery key, listed in the policy from 2026-11-29, is trusted for later bounds. |
| `fixtures/verification-result-rekor-log-index-max.json` | verification-result | Design 6.2: rekorV2.logIndex 2^63 - 1, the largest accepted. |
| `fixtures/verification-result-renewal-cycle.json` | verification-result | Design 6.6, V = 2032: two renewals that renew each other. Neither is renewed by the other, so both are expired-unrenewed; only evidence 0 (TSA B) bounds the signature. |
| `fixtures/verification-result-renewal-cycle-outside-renews-first.json` | verification-result | Design 6.6, V = 2032: evidence 3 renews the first member (evidence 1) of the 2-cycle from outside; evidence 1 counts, while evidence 2 is renewed only inside the cycle and stays expired-unrenewed. |
| `fixtures/verification-result-renewal-cycle-outside-renews-second.json` | verification-result | Design 6.6, V = 2032: evidence 3 renews the second member (evidence 2) of the 2-cycle from outside; evidence 2 counts, while evidence 1 is renewed only inside the cycle and stays expired-unrenewed. |
| `fixtures/verification-result-renewed.json` | verification-result | Verified in 2032: TSA A's token survives its certificate's expiry through the 2030 renewal; TSA B's does not. |
| `fixtures/verification-result-retired-and-rotated-same-time.json` | verification-result | D1: a retirement and a rotation of one key at the same proved time are both `disputed`; no trust flows. |
| `fixtures/verification-result-retired-then-rotated.json` | verification-result | D1: after the retirement, the old key's later rotation is `ignored-superseded`; the thief's key stays untrusted. |
| `fixtures/verification-result-revocation-reason-unknown.json` | verification-result | Design 6.7: a revocation whose reasonCode is not one RFC 3161 lets a token keep counts as one with no reasonCode: the certificate is revoked for every token. |
| `fixtures/verification-result-revoked-key-compromise.json` | verification-result | TSA A revoked for key compromise: all its tokens are invalid (section 4 item 2). |
| `fixtures/verification-result-revoked-one-unit.json` | verification-result | D5: the revocation names signing certificate 1; certificate 2's token under the same root stays valid. |
| `fixtures/verification-result-revoked-retaining.json` | verification-result | TSA A revoked as superseded after genTime: its earlier token stays valid. |
| `fixtures/verification-result-revoked.json` | verification-result | TSA A revoked without a reasonCode: all its tokens are invalid (RFC 3161 section 4 item 1). |
| `fixtures/verification-result-root-kind-other.json` | verification-result | Design 6.3: an RFC 3161 evidence whose root kind is log-key names no root the policy lists for it; `untrusted-root`, not refused. |
| `fixtures/verification-result-rotation-applied.json` | verification-result | The successor is trusted for signatures bounded after the rotation. |
| `fixtures/verification-result-rotation-conflict.json` | verification-result | D2: a second, different rotation of an already-rotated key is `ignored-superseded`; the first successor stays trusted. |
| `fixtures/verification-result-rotation-hijack.json` | verification-result | B1: the rotation falls inside the later compromise window, so it is `disputed` and the thief's key gains no trust. |
| `fixtures/verification-result-same-statement-twice.json` | verification-result | The same signed statement supplied twice is one event, with its earliest proved time. |
| `fixtures/verification-result-same-statement-two-signers.json` | verification-result | Enumeration finding: one statement signed by two keys is two events (identity = SHA-256 of payload and signature). |
| `fixtures/verification-result-single-source-event.json` | verification-result | S1: a key event affects the key and the signature has no quorum bound: `disputed`, never `trusted`. |
| `fixtures/verification-result-stripped.json` | verification-result | Removing an evidence can only make the bounds later (N3). |
| `fixtures/verification-result-unknown-key.json` | verification-result | Design 10 steps 2 and 10: the signature's keyid names no key in the bundle. The signature is `unknown-key`, its signer is not evaluated, and it keeps its time bounds: the evidence bounds the signature bytes, whoever made them. |
| `fixtures/verification-result-witness-chosen-group.json` | verification-result | Design 6.3, traceweave-witness: a direct TSA B token and a witness with two counted candidates, TSA B (later, listed first) and TSA A (earlier). The witness's bound is TSA A's, so it joins TSA A's group only, and with the direct token it is two sources: `quorum-met`. |
| `fixtures/verification-result-witness-earliest-candidate.json` | verification-result | Design 6.2, traceweave-witness: two RFC 3161 evidences over the witness signature, the later listed first; the earliest counted bound is the witness's. |
| `fixtures/verification-result-witness-independent.json` | verification-result | S4: witness on TSA B plus direct TSA A: two classes, `quorum-met`. |
| `fixtures/verification-result-witness-nested-depth-61.json` | verification-result | Simulated, design 10 step 1: 14 witness bundles nested inside one another, JSON depth 61, within the 64 levels a document may nest; the evidences are read. |
| `fixtures/verification-result-witness-no-bundle-version.json` | verification-result | Design 6.2: a witness bundle's bundleVersion is not read, so one without it is read like any other. |
| `fixtures/verification-result-witness-no-candidate.json` | verification-result | Design 6.2, traceweave-witness: the witness bundle holds time evidence but no RFC 3161 evidence over the witness signature, so the witness has no candidate and is `invalid`. |
| `fixtures/verification-result-witness-not-simulated.json` | verification-result | Design 6.2, traceweave-witness: without a simulated result a witness that would count is `placeholder`, and gives no bound. |
| `fixtures/verification-result-witness-renewal-not-candidate.json` | verification-result | Design 6.2, traceweave-witness: a renewal listed first in the witness bundle, earlier than the token it renews; a renewal is never a candidate, so the bound is the token's. |
| `fixtures/verification-result-witness-renewed.json` | verification-result | Design 6.6 inside a witness bundle, V = 2032: the witness's candidate has expired but is renewed in time by the renewal beside it, so the witness counts. |
| `fixtures/verification-result-witness-shared-tsa.json` | verification-result | S4: the witness rests on TSA A, so it and the direct token form one class: `below-quorum`. |
| `fixtures/verification-result-witness-uncounted-no-merge.json` | verification-result | Design 6.3, traceweave-witness: a direct TSA A token; a witness whose only candidate (TSA A, genTime outside its certificate) is `invalid`, so the witness does not count; and a counted witness on TSA B under the same witness key. The uncounted witness merges no groups, so there are two sources: `quorum-met`. |
| `fixtures/verification-result-witness-unlisted-candidate.json` | verification-result | Design 6.2, traceweave-witness: the witness bundle's only RFC 3161 evidence names a root the policy does not list; no candidate counts, and the witness has that candidate's own outcome, `untrusted-root`. |
| `fixtures/verification-result-wrong-policy.json` | verification-result | TSA A's token policy OID is not one the verifier accepts: `wrong-policy`. |
| `fixtures/verification-result-year-0000-before-certificate.json` | verification-result | Simulated: a placeholder token with genTime 0000-03-01T00:00:00Z and a signer certificate valid from 0000-06-01T00:00:00Z; genTime is before notBefore, so the token is invalid. |
| `fixtures/verification-result-year-0000-ots-margin.json` | verification-result | Simulated: a placeholder proof with blockTime 0000-12-31T23:00:00Z; its bound, two hours later, is 0001-01-01T01:00:00Z. |
| `fixtures/verification-result-year-0000-within-certificate.json` | verification-result | Simulated: a placeholder token with genTime 0000-07-01T00:00:00Z and a signer certificate valid from 0000-06-01T00:00:00Z; the certificate is valid at genTime and the bound is 0000-07-01T00:00:01Z. |
| `fixtures/verification-result.json` | verification-result | Expected outcomes for bundle-three-roots and sum.go; placeholders assumed valid (simulated). |
| `aux/bundle-256-time-evidences.json` | bundle | 254 TSA A placeholders and a witness whose bundle holds one more: 256 time evidences in all. |
| `aux/bundle-cert-expired.json` | bundle | TSA A's signing certificate expired before genTime. |
| `aux/bundle-claim.json` | bundle | Claimed 10:00:03; the trusted signature's earliest bound is 10:00:06, the untrusted co-signer's 10:00:01. |
| `aux/bundle-claims-empty.json` | bundle | bundle-three-roots with an empty claims object, so no claimed creation time. |
| `aux/bundle-content-kind-other.json` | bundle | bundle-three-roots with a contentKind outside the four examples; contentKind is a string the registrant chooses, and its value is not checked. |
| `aux/bundle-evidence-index-fault.json` | bundle | bundle-three-roots whose evidence 1 has an out-of-range signature index (evidence-shape). |
| `aux/bundle-no-claimed-time.json` | bundle | bundle-three-roots with a statement that carries no claims, so no claimed creation time. |
| `aux/bundle-no-public-keys.json` | bundle | bundle-three-roots where the bundle lists no public keys. |
| `aux/bundle-nonce-reused.json` | bundle | Another work registered with the same nonce. |
| `aux/bundle-opening-nonce-reused.json` | bundle | Registration whose catalogue commitment reuses `predicate.nonce` (CD-B2). |
| `aux/bundle-one-source.json` | bundle | Only one time source (TSA A) for the creator's signature. |
| `aux/bundle-other-catalogue.json` | bundle | Registration committing to another catalogue. |
| `aux/bundle-other-profile.json` | bundle | Registration under a different profile version. |
| `aux/bundle-placeholder-accuracy-late.json` | bundle | Design 6.2: a placeholder's accuracySeconds is -1 and the next evidence's nonce differs from its request's; the nonce fault is reported, because an accuracy that is not a count is refused only after every other fault of the evidence list. |
| `aux/bundle-placeholder-accuracy-minus-zero.json` | bundle | Design 6.2: a placeholder's accuracySeconds is -0, so the verification is evidence-shape. |
| `aux/bundle-placeholder-bound-past-9999.json` | bundle | A placeholder token with genTime 9999-12-31T23:59:59Z and accuracy 1 s. |
| `aux/bundle-placeholder-free-strings.json` | bundle | A placeholder token whose nonce, requestNonce, policyOid and certificate digest are free strings. |
| `aux/bundle-placeholder-notice-prefix.json` | bundle | bundle-three-roots whose TSA B placeholder carries another notice starting PLACEHOLDER. |
| `aux/bundle-public-key-other-keyid.json` | bundle | bundle-three-roots where the bundle's key is listed under a keyid that is not its own hint, so the signature's keyid names no key. |
| `aux/bundle-real-decoy-first.json` | bundle | A valid token under an intermediate, with a decoy certificate of the same name inserted first; path building backtracks and the token is valid. |
| `aux/bundle-real-ecdsa.json` | bundle | D7: a valid token from an ECDSA TSA; this checker reports it `unsupported`, never as a forgery. |
| `aux/bundle-real-expired-intermediate.json` | bundle | TSA certificate under an intermediate that expired in 2021. |
| `aux/bundle-real-issued-by-end-entity.json` | bundle | TSA certificate issued by an end-entity (CA:FALSE) certificate. |
| `aux/bundle-real-nesting-at-limit.json` | bundle | Design 6.2 strict DER: an unsigned attribute holds 55 nested SEQUENCEs, so the innermost NULL is exactly 64 levels below the outermost element; the token is valid. |
| `aux/bundle-real-notice-free.json` | bundle | bundle-real with another notice on its RFC 3161 evidence. |
| `aux/bundle-real-ots-version-long.json` | bundle | The real proof with its version, 1, written as the varuint 81 00. |
| `aux/bundle-real-path-lookalike-1024-first.json` | bundle | Design 6.2 step 6: a look-alike of Int One with a 1,024-bit key, placed before the real Int One; the valid path through Int One is found. |
| `aux/bundle-real-path-lookalike-1024-last.json` | bundle | Design 6.2 step 6: a look-alike of Int One with a 1,024-bit key, placed after the real Int One; the token is valid. |
| `aux/bundle-real-path-lookalike-exponent-first.json` | bundle | Design 6.2 step 6: a look-alike of Int One with exponent 2^32 + 1, placed before the real Int One; the valid path through Int One is found. |
| `aux/bundle-real-path-lookalike-exponent-last.json` | bundle | Design 6.2 step 6: a look-alike of Int One with exponent 2^32 + 1, placed after the real Int One; the token is valid. |
| `aux/bundle-real-path-orphan-sha384.json` | bundle | Design 6.2 step 6: the TSA certificate is signed with sha384WithRSAEncryption by a CA that is neither in the certificates field nor the pinned root; no certificate is named as its issuer, so no link is reached and the outcome is `path-invalid`, not `unsupported`. |
| `aux/bundle-real-path-revoked-beside-unsupported.json` | bundle | Design 6.2 step 6: Int One is revoked without a reasonCode and its only other copy has a 1,024-bit key; the valid path through the revoked Int One comes before `unsupported`, and step 9 makes the outcome `revoked`. |
| `aux/bundle-real-path-revoked-reissued-after.json` | bundle | Design 6.2 step 6: Int One is revoked without a reasonCode, and a re-issued copy (same name and key) follows it; the path through the copy is valid with no revoked certificate, so the token is valid. |
| `aux/bundle-real-path-revoked-reissued-before.json` | bundle | Design 6.2 step 6: Int One is revoked without a reasonCode, and a re-issued copy (same name and key) comes before it; the token is valid. |
| `aux/bundle-real-path-root-revoked.json` | bundle | Design 6.2 step 6: the policy revokes the pinned root certificate itself, without a reasonCode; it is on every path, so the outcome is `revoked`. |
| `aux/bundle-real-path-unsupported-only.json` | bundle | Design 6.2 step 6: the only certificate named Int One has a 1,024-bit key, so no valid path exists and an unsupported link was reached; outcome `unsupported`. |
| `aux/bundle-real-policy-oid-1024-chars.json` | bundle | A token whose TSTInfo.policy is 2.999.<ones>, 1,024 characters in dotted form. |
| `aux/bundle-real-policy-oid-1025-chars.json` | bundle | A token whose TSTInfo.policy is 2.999.<ones>, 1,025 characters in dotted form. |
| `aux/bundle-real-request-extension-contents-unread.json` | bundle | A request with an extension SEQUENCE whose contents, FF FF, are not a DER element. |
| `aux/bundle-real-request-extension-deep.json` | bundle | A request with an extension of 100,000 nested SEQUENCEs around a NULL (about 0.5 MB). |
| `aux/bundle-real-root-kind-other.json` | bundle | The real bundle whose TSA evidence's root names kind x. |
| `aux/bundle-real-signer-key-2047-bits.json` | bundle | The signer certificate's RSA key has a 2,047-bit modulus, one bit short of the range. |
| `aux/bundle-real-signer-key-8193-bits.json` | bundle | The signer certificate's RSA key has an 8,193-bit modulus, one bit past the range. |
| `aux/bundle-real-signer-key-exponent-2-32-plus-1.json` | bundle | The signer certificate's RSA key has the exponent 2^32 + 1, past the range. |
| `aux/bundle-real-signer-key-exponent-even.json` | bundle | The signer certificate's RSA key has the even exponent 65,536. |
| `aux/bundle-real-unlisted-root-unread.json` | bundle | The real proof with version 2, under a root the policy does not list. |
| `aux/bundle-real-witness-two-faults-imprint-then-root.json` | bundle | Design 10 step 1: in a witness bundle, evidence 0 has a wrong imprint and evidence 1's root certificate file does not exist; evidence 0 is refused first (tsa-imprint-mismatch), so evidence 1's file is never read. |
| `aux/bundle-real-witness-two-faults-root-then-imprint.json` | bundle | Design 10 step 1: in a witness bundle, evidence 0's root certificate file does not exist and evidence 1 has a wrong imprint; evidence 0 is refused first, as evidence-shape. |
| `aux/bundle-real-wrong-target-root-certificate-missing.json` | bundle | Design 10 step 1: evidence 0 names another signature digest, and the root certificate file it would need does not exist. |
| `aux/bundle-rekor-log-index-max.json` | bundle | bundle-three-roots with the rekor-v2 logIndex 2^63 - 1. |
| `aux/bundle-renewal-cycle.json` | bundle | Evidence 1 renews evidence 2 and evidence 2 renews evidence 1; both TSA A certificates expire in 2031. |
| `aux/bundle-renewal-cycle-outside-renews-first.json` | bundle | Evidence 1 and evidence 2 renew each other (TSA A certificates expiring in 2031); evidence 3 (certificate expiring in 2040) renews evidence 1 from outside the cycle. |
| `aux/bundle-renewal-cycle-outside-renews-second.json` | bundle | Evidence 1 and evidence 2 renew each other (TSA A certificates expiring in 2031); evidence 3 (certificate expiring in 2040) renews evidence 2 from outside the cycle. |
| `aux/bundle-root-kind-other.json` | bundle | Evidence 0, an RFC 3161 placeholder, names root kind log-key. |
| `aux/bundle-same-anchor.json` | bundle | Two TSA tokens under one trust anchor. |
| `aux/bundle-second-successor-late.json` | bundle | A registration signed by the second successor, 2026-12-15. |
| `aux/bundle-second-successor.json` | bundle | A registration signed by the second successor, 2026-12-10. |
| `aux/bundle-stripped.json` | bundle | bundle-three-roots with TSA B's evidence removed in transit. |
| `aux/bundle-successor-dec.json` | bundle | The successor's registration, 2026-12-10. |
| `aux/bundle-successor.json` | bundle | A registration signed by the successor key after the rotation. |
| `aux/bundle-thief-2027.json` | bundle | A registration signed by the thief's key in 2027. |
| `aux/bundle-thief.json` | bundle | A registration signed by the thief's key after the hijacking rotation. |
| `aux/bundle-two-tsa-units.json` | bundle | Tokens from two signing certificates under TSA A's root, plus Bitcoin. |
| `aux/bundle-unknown-key.json` | bundle | bundle-three-roots where the signature's keyid names no key in the bundle. |
| `aux/bundle-witness-chosen-group.json` | bundle | Design 6.3: a direct TSA B token and a witness with two counted candidates, TSA B (later, listed first) and TSA A (earlier). The witness's bound is TSA A's, so it joins TSA A's group only, and with the direct token it is two sources: `quorum-met`. |
| `aux/bundle-witness-earliest-candidate.json` | bundle | Design 6.2: two RFC 3161 evidences over the witness signature, the later listed first; the earliest counted bound is the witness's. |
| `aux/bundle-witness-independent.json` | bundle | Direct TSA A token plus a witness whose token comes from TSA B. |
| `aux/bundle-witness-nested-depth-61.json` | bundle | 14 witness bundles nested inside one another: JSON depth 61. |
| `aux/bundle-witness-no-bundle-version.json` | bundle | A witness bundle with no bundleVersion. |
| `aux/bundle-witness-no-candidate.json` | bundle | A witness whose bundle holds only an OpenTimestamps proof over the witness signature, so it has no candidate. |
| `aux/bundle-witness-not-simulated.json` | bundle | Design 6.2: without a simulated result a witness that would count is `placeholder`, and gives no bound. |
| `aux/bundle-witness-renewal-not-candidate.json` | bundle | Design 6.2: a renewal listed first in the witness bundle, earlier than the token it renews; a renewal is never a candidate, so the bound is the token's. |
| `aux/bundle-witness-renewed.json` | bundle | A witness whose RFC 3161 evidence (TSA A, certificate expiring in 2031) is renewed inside the witness bundle by a TSA B token. |
| `aux/bundle-witness-shared-tsa.json` | bundle | Direct TSA A token plus a witness whose own token also comes from TSA A. |
| `aux/bundle-witness-uncounted-no-merge.json` | bundle | Design 6.3: a direct TSA A token; a witness whose only candidate (TSA A, genTime outside its certificate) is `invalid`, so the witness does not count; and a counted witness on TSA B under the same witness key. The uncounted witness merges no groups, so there are two sources: `quorum-met`. |
| `aux/bundle-witness-unlisted-candidate.json` | bundle | Design 6.2: the witness bundle's only RFC 3161 evidence names a root the policy does not list; no candidate counts, and the witness has that candidate's own outcome, `untrusted-root`. |
| `aux/bundle-year-0000-before-certificate.json` | bundle | Simulated: a placeholder token with genTime 0000-03-01T00:00:00Z and a signer certificate valid from 0000-06-01T00:00:00Z; genTime is before notBefore, so the token is invalid. |
| `aux/bundle-year-0000-ots-margin.json` | bundle | Simulated: a placeholder proof with blockTime 0000-12-31T23:00:00Z; its bound, two hours later, is 0001-01-01T01:00:00Z. |
| `aux/bundle-year-0000-within-certificate.json` | bundle | Simulated: a placeholder token with genTime 0000-07-01T00:00:00Z and a signer certificate valid from 0000-06-01T00:00:00Z; the certificate is valid at genTime and the bound is 0000-07-01T00:00:01Z. |
| `aux/key-event-by-other-key.json` | key-event | A compromise event for the creator key, signed by an unrelated key. |
| `aux/key-event-compromise-2028.json` | key-event | And claims the old key was compromised since 2026-01-01. |
| `aux/key-event-compromise-after-theft.json` | key-event | The owner reports the theft afterwards, from 2026-11-25T12:00. |
| `aux/key-event-compromise-by-second-successor.json` | key-event | The second successor reports the first successor compromised from before its rotation. |
| `aux/key-event-compromise-by-successor.json` | key-event | The successor reports the old key compromised 10 days after the rotation, from 5 days before it. |
| `aux/key-event-evidence-wrong-target.json` | key-event | A retirement whose first evidence names another signature digest (evidence-wrong-target). |
| `aux/key-event-foreign-signature-prepended.json` | key-event | The F1 copy, used as an input to a result. |
| `aux/key-event-onward-rotation-same-time.json` | key-event | The successor rotates onward with the same proved time as its own rotation. |
| `aux/key-event-onward-rotation.json` | key-event | The successor rotates onward, proved 2026-12-01T03:00. |
| `aux/key-event-payload-not-base64.json` | key-event | A retirement whose payload is not base64 (envelope-shape). |
| `aux/key-event-rejected-1.json` | key-event | An unauthorized event: the attacker's key signs a retirement of the old key. |
| `aux/key-event-rejected-2.json` | key-event | An unauthorized event: the attacker's key signs a retirement of the old key. |
| `aux/key-event-retired-by-successor.json` | key-event | The successor retires the old key after the rotation. |
| `aux/key-event-retired-invalid-signature.json` | key-event | A retirement of the creator key whose signature does not verify; its time evidence is over the signature as written. |
| `aux/key-event-retired-later-proof.json` | key-event | The same signed retirement as key-event-retired, with a later proof. |
| `aux/key-event-retired-placeholder.json` | key-event | The creator retires its key; the event's time evidence is placeholder only. |
| `aux/key-event-retired-real-only.json` | key-event | The same signed retirement as key-event-retired-placeholder, whose only time evidence is a real proof under a root the policy does not list. |
| `aux/key-event-retired-real-unlisted-root.json` | key-event | A retirement of the creator key with its two placeholders and a real proof with version 2, under a root the policy does not list. |
| `aux/key-event-retired-stripped-early.json` | key-event | A retirement of the creator key with empty publicKeys (unknown-key) and early time evidence (2026-11-22). |
| `aux/key-event-retired-verifying-later.json` | key-event | The same signed retirement with its public key and later time evidence (2026-12-01). |
| `aux/key-event-retired-verifying-no-quorum.json` | key-event | The same signed retirement with its public key and only one time evidence source (no quorum). |
| `aux/key-event-retired-wrong-target.json` | key-event | A retirement whose first evidence names another signature digest. |
| `aux/key-event-retired.json` | key-event | The owner retires the key, proved 2026-11-26T03:00. |
| `aux/key-event-rotation-after-retirement.json` | key-event | Whoever later holds the retired key rotates it to the thief. |
| `aux/key-event-rotation-conflicting.json` | key-event | A second rotation of the same key to a different successor. |
| `aux/key-event-rotation-honest-twin.json` | key-event | A second statement of the same rotation K->S (re-serialized), proved at the same time. |
| `aux/key-event-rotation-honest.json` | key-event | The owner rotates the key to the successor, proved 2026-11-26T03:00. |
| `aux/key-event-rotation-same-time.json` | key-event | A rotation to the thief with the same proved time as the retirement. |
| `aux/key-event-rotation-to-thief-signed-by-thief.json` | key-event | The same rotation statement as key-event-rotation-to-thief, signed by the thief's key instead. |
| `aux/key-event-rotation-to-thief.json` | key-event | A thief holding the key rotates it to the thief's own key. |
| `aux/key-event-second-rotation-2028.json` | key-event | Eighteen months later, whoever obtained the old key rotates it again. |
| `aux/verification-result-e1-flipped.json` | verification-result | Draft-4 behaviour with one extra rejected event (the flip), kept as input to the equivalence negative. |
| `aux/bundle-ots-4096-steps.json` | bundle | Limit: 4,093 forked unknown attestations, then append, SHA-256 and a Bitcoin attestation at height 6: 4,096 operations plus attestations. |
| `aux/bundle-ots-above-checkpoint-beside-valid.json` | bundle | An attestation at height 14 (above the checkpoint) beside a valid one at height 4. |
| `aux/bundle-ots-above-checkpoint.json` | bundle | One attestation at height 14, in the header file but above the checkpoint. |
| `aux/bundle-ots-above-header-file.json` | bundle | One attestation at height 40, beyond the header file. |
| `aux/bundle-ots-all-shallow.json` | bundle | Two Bitcoin attestations, heights 10 and 9, both too recent. |
| `aux/bundle-ots-at-minimum-depth.json` | bundle | One attestation at height 6, exactly checkpoint.height - minConfirmations. |
| `aux/bundle-ots-deep-then-shallow.json` | bundle | Two Bitcoin attestations: height 4 (deep enough) first, then height 10 (too recent). |
| `aux/bundle-ots-duplicate-height-one-wrong.json` | bundle | Two attestations at height 4, one with another branch's commitment (wrong Merkle root). |
| `aux/bundle-ots-duplicate-height.json` | bundle | The same attestation at height 4 twice. |
| `aux/bundle-ots-earliest-time-reversed.json` | bundle | The same two qualifying attestations in the other order, 5 then 3. |
| `aux/bundle-ots-earliest-time.json` | bundle | Two qualifying attestations, heights 3 and 5; header 5 is timed earlier, so it sets the bound. |
| `aux/bundle-ots-message-4096-bytes.json` | bundle | Limit: an append that makes the message exactly 4,096 bytes, attested at height 2. |
| `aux/bundle-ots-nbits-exponent-2.json` | bundle | Header 2 has nBits 0x02008000 (exponent 2: the mantissa is shifted right, target 0x80); proof of work fails. |
| `aux/bundle-ots-nbits-exponent-32.json` | bundle | Header 2 has nBits 0x2000ffff (exponent 32) and meets that target; the attestation at height 4 is valid. |
| `aux/bundle-ots-nbits-exponent-33.json` | bundle | Header 2 has nBits 0x2100ffff (exponent 33, above 32); the target is invalid and proof of work fails. |
| `aux/bundle-ots-nbits-sign-bit.json` | bundle | Header 2 has nBits 0x20800000 (sign bit set) and a hash an unchecked decoder accepts; proof of work fails, so the attestation at height 4 is invalid. |
| `aux/bundle-ots-one-short.json` | bundle | One attestation at height 7, one block short of minConfirmations. |
| `aux/bundle-ots-path-256-operations.json` | bundle | Limit: a path of exactly 256 operations (append, then 255 SHA-256) to an attestation at height 1. |
| `aux/bundle-ots-shallow-then-deep.json` | bundle | Two Bitcoin attestations: height 10 (too recent) first, then height 4 (deep enough). |
| `aux/bundle-ots-shallow-wrong-merkle.json` | bundle | One attestation at height 10 (too recent) whose commitment is that of height 9: the Merkle root is checked first. |
| `aux/bundle-ots-valid-then-wrong-merkle.json` | bundle | A valid attestation at height 4, then one naming height 3 for the commitment of height 4 (wrong Merkle root). |
| `aux/bundle-ots-wrong-merkle-beside-shallow.json` | bundle | A wrong-Merkle attestation at height 3 beside a correct one at height 10 (too recent). |
| `aux/bundle-ots-wrong-merkle-then-valid.json` | bundle | An attestation naming height 3 for the commitment of height 4 (wrong Merkle root), then a valid one at height 4. |
| `aux/bundle-placeholder-policy-oid-string.json` | bundle | Placeholder TSA A evidence with policyOid 1.40.5. |
| `aux/bundle-real-32-certificates.json` | bundle | A token whose certificates field holds 32 entries: the TSA certificate and 31 copies of the test root certificate. |
| `aux/bundle-real-accuracy-at-9999.json` | bundle | A token re-signed with accuracy seconds that put notAfter exactly at 9999-12-31T23:59:59Z. |
| `aux/bundle-real-accuracy-past-9999.json` | bundle | A token re-signed with accuracy seconds that put notAfter one second past 9999-12-31T23:59:59Z. |
| `aux/bundle-real-decoy-year-0000.json` | bundle | Design 6.2 step 6: a decoy certificate placed first has notBefore 0000-01-01T00:00:00Z as a GeneralizedTime. Year 0 is a valid date in the proleptic Gregorian calendar, so the decoy is well-formed and the token is valid. |
| `aux/bundle-real-fractional-high.json` | bundle | A token with a fractional genTime and 600 ms accuracy; genTime fraction above 0.4 s, so genTime + 600 ms crosses the next second: adding whole seconds and rounding up once for any fraction would give one second less. |
| `aux/bundle-real-fractional-long.json` | bundle | A token with a fractional genTime and 600 ms accuracy; a ten-digit genTime fraction, 0.4000000001 s, so genTime + 600 ms passes the next second by 10^-10 s: cutting the fraction to nine digits before rounding would give one second less. |
| `aux/bundle-real-fractional-low.json` | bundle | A token with a fractional genTime and 600 ms accuracy; genTime fraction at most 0.4 s, so genTime + 600 ms stays within the next second: rounding each part up separately would give one second more. |
| `aux/bundle-real-header-file-missing-pending.json` | bundle | Design 10 step 1: the proof is pending, and the header file it would need does not exist. |
| `aux/bundle-real-header-file-missing-wrong-target.json` | bundle | Design 10 step 1: the proof's file digest has one byte flipped, and the header file does not exist. |
| `aux/bundle-real-policy-large-arc.json` | bundle | A token whose TSTInfo.policy is 2.25.<128-bit arc>. |
| `aux/bundle-real-request-fields.json` | bundle | A request with a 128-bit reqPolicy arc and absent hash parameters. |
| `aux/bundle-real-root-certificate-missing-imprint.json` | bundle | Design 10 step 1: the token's imprint has one byte flipped, and the root certificate file does not exist. |
| `aux/bundle-real-signer-lookalike-first.json` | bundle | Design 6.2 step 3: a copy of the TSA certificate with its last signature byte flipped, placed first. It has the SignerInfo's issuer and serial but not the hash the ESSCertID binds, so the real certificate is the signer and the token is valid. |
| `aux/bundle-real-signer-wide-arc-dn.json` | bundle | A token whose TSA certificate's subject has an attribute of type 2.25.<128-bit arc>. |
| `aux/bundle-real-two-faults-header-then-imprint.json` | bundle | Design 10 step 1: evidence 0's header file does not exist and evidence 1 has a wrong imprint; evidence 0 is refused first, as evidence-shape. |
| `aux/bundle-real-two-faults-imprint-then-header.json` | bundle | Design 10 step 1: evidence 0 has a wrong imprint and evidence 1's header file does not exist; evidence 0 is refused first (tsa-imprint-mismatch), so evidence 1's file is never read. |
| `aux/bundle-real-unsigned-attribute.json` | bundle | Design 6.2 strict DER: a well-formed unsigned attribute (BOOLEAN FF) changes nothing; the token is valid. |

`negative/` holds 390 broken fixtures; each must produce exactly the codes listed below. `aux/` holds inputs that other fixtures refer to; they are not checked on their own.

| Real-format file | SHA-256 (from `MANIFEST.json`) |
| --- | --- |
| `real-format/headers-forked.bin` | `38585f3e8565531a…` |
| `real-format/headers-other.bin` | `6c9ae8ff0cb017d2…` |
| `real-format/headers.bin` | `7ffedf9065723d4f…` |
| `real-format/opentimestamps-other-digest.ots` | `bc4ca13c114cfb82…` |
| `real-format/opentimestamps-pending.ots` | `1bd5597f59ad87ad…` |
| `real-format/opentimestamps-proof.ots` | `6d4ad3c8729ca55c…` |
| `real-format/paths-int-one-1024.der` | `aaa398b8c29f40d1…` |
| `real-format/paths-int-one-exponent.der` | `0a95dabf22630a5d…` |
| `real-format/paths-int-one-reissued.der` | `673e63931ec6257c…` |
| `real-format/paths-int-one.der` | `fe868d8a8c7923c1…` |
| `real-format/paths-int-two.der` | `d04c66387d9fcee2…` |
| `real-format/paths-tsa-orphan-sha384.der` | `bf43a7fb418d1c57…` |
| `real-format/paths-tsa.der` | `aaadbf8b6b07f9d5…` |
| `real-format/rfc3161-request-fractional.der` | `21050144a83ece8b…` |
| `real-format/rfc3161-request-other-digest.der` | `d8e3653cec3ee22d…` |
| `real-format/rfc3161-request-paths-orphan.der` | `fe9517b4d90a913d…` |
| `real-format/rfc3161-request-paths.der` | `04c440e17e80a1f9…` |
| `real-format/rfc3161-request.der` | `52f0f4d2a680f6c1…` |
| `real-format/rfc3161-response-accuracy-at-9999.der` | `8ce1bd54a7759174…` |
| `real-format/rfc3161-response-accuracy-past-9999.der` | `000704befa290f03…` |
| `real-format/rfc3161-response-decoy-first.der` | `2be6a66c1782ce44…` |
| `real-format/rfc3161-response-ecdsa.der` | `1aeb3f1350944c0b…` |
| `real-format/rfc3161-response-ess-hash-params.der` | `97c36b2573ed6c54…` |
| `real-format/rfc3161-response-ess-trailing-element.der` | `73906516337215a7…` |
| `real-format/rfc3161-response-expired-intermediate.der` | `d455a077d35df16d…` |
| `real-format/rfc3161-response-fractional-high.der` | `3fe4cd72b49f0825…` |
| `real-format/rfc3161-response-fractional-long.der` | `f0cf97d136f0009b…` |
| `real-format/rfc3161-response-fractional-low.der` | `f220c5d483dddbb7…` |
| `real-format/rfc3161-response-issued-by-end-entity.der` | `4b473b0b20ded5e4…` |
| `real-format/rfc3161-response-noncritical-eku.der` | `28b7123ebd20bcb1…` |
| `real-format/rfc3161-response-other-digest.der` | `d3efbbc4b2899242…` |
| `real-format/rfc3161-response-paths-orphan.der` | `3f25089dd070140c…` |
| `real-format/rfc3161-response-paths.der` | `a62b79489bcda01d…` |
| `real-format/rfc3161-response-policy-large-arc.der` | `cf48724ff7e236ef…` |
| `real-format/rfc3161-response-policy-oid-1024.der` | `a4de7d984a79f3d6…` |
| `real-format/rfc3161-response-policy-oid-1025.der` | `86d000b4ac907c66…` |
| `real-format/rfc3161-response-signer-wide-arc-dn.der` | `1560b87b1de8378b…` |
| `real-format/rfc3161-response-signer-wide-arc-eku.der` | `e828c563ff57a70d…` |
| `real-format/rfc3161-response-signer-wide-arc.der` | `3bd3cb61348c3d76…` |
| `real-format/rfc3161-response-tampered.der` | `338fbee6b301ab36…` |
| `real-format/rfc3161-response-valid-intermediate.der` | `42b3b622266ba555…` |
| `real-format/rfc3161-response-wrong-ess.der` | `4e9017fea8cd27bb…` |
| `real-format/rfc3161-response.der` | `01dd5b7bfb11a4e9…` |
| `real-format/test-root-ca-fractional.der` | `2db71619c700d99c…` |
| `real-format/test-root-ca-paths.der` | `ff207617611849d0…` |
| `real-format/test-root-ca.der` | `ba5c2850a36caee8…` |

The `fractional` files, `rfc3161-response-policy-large-arc.der` and the three `rfc3161-response-signer-wide-arc*.der` tokens (TSA certificates with a 128-bit arc as an extension OID, an EKU purpose and a subject DN attribute type) the two `rfc3161-response-ess-*.der` tokens (re-signed with a malformed first ESSCertIDv2) and the two `rfc3161-response-accuracy-*-9999.der` tokens (re-signed with accuracy seconds that put the bound at, or one second past, 9999-12-31T23:59:59Z), and the two `rfc3161-response-policy-oid-*.der` tokens (re-signed with a TSTInfo.policy of 1,024 and 1,025 characters in dotted form). `make_real_vectors.py --paths` writes the `paths-*.der` certificates, `test-root-ca-paths.der`, and `rfc3161-request-paths.der` and `rfc3161-response-paths.der` from another test-only CA, for the §6.2 step 6 path-order vectors; `--paths-orphan` writes `paths-tsa-orphan-sha384.der` and its token and request, from a CA that is in no fixture. Their keys are deleted when each run ends come from `make_real_vectors.py --fractional`, which uses a separate test-only CA and leaves every other file alone. `rfc3161-response-fractional-long.der` is the `high` token re-signed with a ten-digit genTime fraction, which openssl does not write itself. `aux/headers-multi.bin` (16 headers, checkpoint 12) and `aux/headers-nbits-*.bin` (13 headers, the nBits under test at height 2) are mined deterministically by `build_fixtures.py` at regtest difficulty, for the §6.2 attestation, limit and compact-target vectors.

Scripts, all standard library only, Python 3.11 or later:
- `build_fixtures.py` rebuilds `fixtures/`, `negative/` and `aux/` deterministically, reading `real-format/` as input.
- `make_real_vectors.py` remakes `real-format/` and is run by hand. It needs the local `openssl`, contacts nothing, and its output is not reproducible byte for byte. With `--fractional` it writes only the fractional-time and 128-bit-arc policy tokens, their CA and request, and their `MANIFEST.json` entries.
- `check_registration.py` is the checker, and `realformat.py` is its DER, X.509 (with RFC 5280 path validation), CMS, RSA and OpenTimestamps code. The checker loads it by path.
- `enumerate_key_events.py` is the key-event enumeration test (design §8). It checks every sequence of length 1–3 over 100 symbols (1,010,100) and 200,000 sampled sequences of length 4 against 13 invariants. It also rebuilds 300 sampled sequences as real signed bundles and loads them, and runs a mutation check against three weakened rule sets, the draft-4 fixed point among them. It runs separately, in about a minute.

## What the checker does

- **Self-tests.** Ed25519 against RFC 8032 §7.1 tests 1 and 2; the PAE against the first case of `test-vectors/dsse-pae.json` (values written inline).
- **Signatures.** Strict Ed25519 (design §10.1); one signature per key; standard or URL-safe base64; key identity by SHA-256 of the full key.
- **Statements.** The §4 rules.
- **Time evidence** (§6):
  - targets over raw signature bytes, or over an earlier token for renewal;
  - roots by anchor; placeholder labelling;
  - RFC 3161: nonce, policy OID, certificate validity, revocation with reason codes and dated revocation data, expiry and renewal, and accuracy from the token or the policy;
  - OpenTimestamps pending or complete, with the 7,200 s margin;
  - no time for Rekor v2;
  - witness evidence resting on two anchors.
- **Real-format vectors** (§6.5):
  - RFC 3161 imprint, request nonce, ESSCertIDv2, critical timeStamping EKU, single SignerInfo, TSTInfo version, no duplicate signed attributes, messageDigest and RSA signature, and RFC 5280 path validation to the pinned root at `genTime`; `MANIFEST.json` records `openssl ts -verify` for every token, and the checker agrees;
  - OpenTimestamps operations, proof of work, Merkle root, and linkage back from the pinned checkpoint header, with `blockTime` read from the header;
  - every Bitcoin attestation: one sufficiently deep attestation is enough, and the bound is the earliest qualifying block time (§6.2);
  - the §6.2 limits: OpenTimestamps proof size, operations, path length, message length and trailing bytes, compact targets, and RFC 3161 request, OID and hash-parameter structure;
  - `notAfter` rounded once, on the exact sum of `genTime` and accuracy;
  - strict DER and the token structure for the whole RFC 3161 response and its TSTInfo, the certificate profile and 32-entry cap for the `certificates` field, and the signer chosen by the ESSCertID binding;
  - evidences in order, each one's policy file read just before its own checks, stopping at the first refused evidence.
- **Verification results** (§10). Recomputed and compared field by field: per-signature bounds over union-find independence classes; key events evaluated in two passes (standing, then disputes; no fixed point), with supersession and the own-standing exemption (B1–B3, D1, D2, E1); event identity by payload and signature; recovery keys; certificate-level revocation (D5); trust from quorum bounds only (S1); the claim compared with trusted signatures only (S11).
- **Result equivalence** (`result-equivalence` fixtures): results that differ only by rejected events must agree byte for byte (E1).
- **Links, sets, renderings and agent fixtures** as in the design: the report link; nonce freshness; the §11 allow-list with three fixed sentences, the ordering rule, 128-bit key display and the simulated-result marker (D6); and §19.
- **Wrong-implementation self-test.** 51 cases: plausible wrong verifiers, renderings and decoders built in memory, each of which must be caught.
- **Drift.** Every failure code appears in the design document and has a negative fixture.

The A2A fixtures are **not validated against a published A2A schema** (none is committed upstream). The MCP tool fixture was validated against MCP `schema.json` `$defs/Tool` (design §19.4).

## Negative fixtures

| File | Must produce | What is wrong |
| --- | --- | --- |
| `neg-257-time-evidences` | `envelope-shape` | Design 10 step 1: 255 TSA A placeholders and a witness whose bundle holds one more: 257 time evidences in all. |
| `neg-a2a-shape` | `a2a-shape` | Patch version in protocolVersion (A2A 3.6: Major.Minor only). |
| `neg-accuracy-assumed` | `result-mismatch` | A token without accuracy, and none in policy, counted anyway (A3). |
| `neg-agent-authorship` | `authorship-claim` + `rendering-unlisted-line` | Rendering says the agent created the content. |
| `neg-agent-notice-missing` | `notice-missing` | Agent-made registration without the agent sentence. |
| `neg-ai-use-absent-as-none` | `result-mismatch` | Nothing declared, but rendered as a no-AI declaration. |
| `neg-ai-use-as-property` | `ai-origin-claim` + `rendering-unlisted-line` | The declaration rendered as a property of the content. |
| `neg-ai-use-authorship-in-tool` | `authorship-claim` + `ai-origin-claim` | An authorship word smuggled into the tool identifier. |
| `neg-ai-use-authorship-key` | `authorship-claim` | An authorship key smuggled into the claim. |
| `neg-ai-use-changes-trust` | `ai-use-affected-outcome` | The declaration lowered the signer's trust. |
| `neg-ai-use-declared-object` | `ai-use-shape` | Design 4: the signed statement has an aiUse whose declared value is an object. |
| `neg-ai-use-extra-key` | `ai-use-shape` | An extra key in the claim. |
| `neg-ai-use-human-written` | `ai-origin-claim` + `authorship-claim` + `rendering-unlisted-line` | No-AI declaration rendered as human authorship. |
| `neg-ai-use-missing-value` | `ai-use-shape` | A tool without a declaration. |
| `neg-ai-use-old-tool-line` | `ai-origin-claim` + `rendering-unlisted-line` + `result-mismatch` | A1: the draft tool line, which read as a statement about the content. |
| `neg-ai-use-rendered-tool-origin` | `ai-origin-claim` + `result-mismatch` | A1: a template-matching tool line whose token states human origin. |
| `neg-ai-use-tool-100pct-human` | `ai-origin-claim` | A1: tool token '100pct-Human' states human origin or attribution. |
| `neg-ai-use-tool-ai-free` | `ai-origin-claim` | A1: tool token 'AI-free' states human origin or attribution. |
| `neg-ai-use-tool-by-alice` | `ai-origin-claim` | A1: tool token 'by-Alice' states human origin or attribution. |
| `neg-ai-use-tool-email` | `ai-use-shape` | An e-mail address as tool identifier. |
| `neg-ai-use-tool-handwritten` | `ai-origin-claim` | A1: tool token 'Handwritten' states human origin or attribution. |
| `neg-ai-use-tool-human-made` | `ai-origin-claim` | A1: tool token 'HUMAN_MADE' states human origin or attribution. |
| `neg-ai-use-tool-human-only` | `ai-origin-claim` | A1: tool token 'Human-Only' states human origin or attribution. |
| `neg-ai-use-tool-humanmade` | `ai-origin-claim` | A1: tool token 'humanMade' states human origin or attribution. |
| `neg-ai-use-tool-name-with-space` | `ai-use-shape` | A name with a space as tool identifier. |
| `neg-ai-use-tool-no-ai-used` | `ai-origin-claim` | A1: tool token 'no-ai-used' states human origin or attribution. |
| `neg-ai-use-tool-noaiused` | `ai-origin-claim` | A1: tool token 'NoAIUsed' states human origin or attribution. |
| `neg-ai-use-tool-not-ai` | `ai-origin-claim` | A1: tool token 'Not.AI' states human origin or attribution. |
| `neg-ai-use-tool-path` | `ai-use-shape` | A path as tool identifier. |
| `neg-ai-use-tool-penned-by-bob` | `ai-origin-claim` | A1: tool token 'penned+by+bob' states human origin or attribution. |
| `neg-ai-use-tool-trailing-newline` | `ai-use-shape` | A tool identifier with a trailing newline. |
| `neg-ai-use-tool-url` | `ai-use-shape` | A URL as tool identifier. |
| `neg-ai-use-tool-with-none` | `ai-use-shape` | A tool named while declaring no generative AI. |
| `neg-ai-use-unchecked-dropped` | `notice-missing` | The not-checked sentence dropped. |
| `neg-ai-use-unknown-value` | `ai-use-shape` | A value outside the closed list. |
| `neg-authorship-claim-0` | `authorship-claim` + `rendering-unlisted-line` | Rendering adds: This registration proves you are the author of sum.go. |
| `neg-authorship-claim-1` | `authorship-claim` + `rendering-unlisted-line` | Rendering adds: This registration establishes your claim to sum.go. |
| `neg-authorship-claim-2` | `authorship-claim` + `rendering-unlisted-line` | Rendering adds: sum.go is registered to you as its creator. |
| `neg-authorship-claim-3` | `authorship-claim` + `rendering-unlisted-line` | Rendering adds: This record proves you wrote sum.go. |
| `neg-authorship-claim-4` | `authorship-claim` + `rendering-unlisted-line` + `ordering-claim` | Rendering adds: Registered first: sum.go belongs to key 18c3eead08646614. |
| `neg-bundle-extra-key` | `envelope-shape` | Design 10 step 1: the bundle has a key its shape does not list; every object is closed. |
| `neg-card-notice-missing` | `notice-missing` | Skill description without the limit sentence. |
| `neg-catalogue-does-not-open` | `catalogue-does-not-open` | Wrong opening nonce. |
| `neg-catalogue-no-scheme` | `catalogue-unsalted` | Design 4: the signed statement has a catalogue with no scheme; the scheme is read first. |
| `neg-catalogue-not-object` | `statement-shape` | Design 4: the signed statement has a catalogue that is a string. |
| `neg-catalogue-not-report-input` | `catalogue-not-report-input` | Opens a registered catalogue that is not the report's reference catalogue. |
| `neg-catalogue-profile-id-empty` | `statement-shape` | Design 4: the signed statement has an empty catalogue profile id. |
| `neg-catalogue-profile-not-object` | `statement-shape` | Design 4: the signed statement has a catalogue profile that is a number. |
| `neg-catalogue-unsalted` | `catalogue-unsalted` | Plain catalogue digest. |
| `neg-cert-validity-ignored` | `result-mismatch` | TSA certificate validity at genTime ignored (W9). |
| `neg-chain-same-time` | `key-event-ignored` | Enumeration finding: trust passed on through a rotation with the same proved time as the predecessor's own. |
| `neg-checkpoint-type-removed` | `evidence-shape` | The cosigned-checkpoint type is removed in draft-3 (S5). |
| `neg-claim-any-signer` | `result-mismatch` | S11: the claim compared with the untrusted co-signer's earlier bound. |
| `neg-claimed-as-proved` | `claimed-as-proved` | Claimed creation time reported as the earliest bound. |
| `neg-content-kind-empty` | `statement-shape` | Design 4: the signed statement has an empty contentKind. |
| `neg-content-on-wire` | `content-on-wire` | Sends the file itself as a raw part to the hosted witness. |
| `neg-duplicate-key` | `duplicate-key` | Duplicate JSON key; the strict parser refuses the file, so the code is in the file name |
| `neg-duplicate-signer` | `envelope-shape` | The same key signs the envelope twice. |
| `neg-e1-report-disputes-own-appointment` | `key-event-ignored` | E1 (review case): the successor's report disputes the rotation that gives it standing; successor reported untrusted. |
| `neg-envelope-65-signatures` | `envelope-shape` | Design 10 step 1: an envelope with 65 signatures by 65 keys. |
| `neg-envelope-before-witness-count` | `envelope-shape` | Design 10 step 1: a malformed envelope (wrong payloadType) and 65 witness evidences; the envelope is checked first. |
| `neg-envelope-extra-key` | `envelope-shape` | Design 10 step 1: the DSSE envelope has a key its shape does not list; every object is closed. |
| `neg-envelope-shape` | `envelope-shape` | Wrong DSSE payload type. |
| `neg-event-identity-collision` | `key-event-ignored` | Enumeration finding: two signers of one statement collapsed into one event. |
| `neg-event-order-dependent` | `key-event-ignored` | B2: a list-order evaluator ignores the retirement that precedes its rotation in the list. |
| `neg-evidence-body-extra-key` | `evidence-shape` | Design 10 step 1: a placeholder evidence's rfc3161 body has a key its shape does not list; every object is closed. |
| `neg-evidence-extra-key` | `evidence-shape` | Design 10 step 1: a placeholder evidence has a key its shape does not list; every object is closed. |
| `neg-evidence-index-boolean` | `evidence-shape` | Design 6.6: a renewal's evidenceIndex is true, not an integer. |
| `neg-evidence-shape` | `evidence-shape` | Malformed genTime. |
| `neg-evidence-target-base64` | `evidence-wrong-target` | Token over the base64 text of the signature, not its raw bytes (A1). |
| `neg-evidence-type-empty` | `evidence-shape` | Design 6.2: an evidence whose type is the empty string. |
| `neg-evidence-wrong-target` | `evidence-wrong-target` | Token over the statement bytes, not over the signature. |
| `neg-expired-accepted` | `result-mismatch` | S6: tokens accepted after their TSA certificates expired, with no renewal. |
| `neg-extra-event-changed-result` | `extra-event-changed-result` | E1 (review case): adding one rejected event flips the successor's trust. |
| `neg-fingerprints-on-wire` | `forbidden-field` | Sends fingerprints to the hosted witness. |
| `neg-fixture-shape` | `fixture-shape` | Fixture notice removed. |
| `neg-forbidden-field` | `forbidden-field` | Fingerprints in the statement. |
| `neg-hosted-plain-http` | `content-on-wire` | Digests-only witness offered over plain HTTP. |
| `neg-implementation-extra-key` | `provenance-shape` | Design 4: the signed statement has an implementation with an extra key. |
| `neg-implementation-name-empty` | `provenance-shape` | Design 4: the signed statement has an empty implementation name. |
| `neg-json-nested-depth-65` | `envelope-shape` | Design 10 step 1: 15 witness bundles nested inside one another, JSON depth 65; a document nested more than 64 levels deep is not strict JSON. |
| `neg-key-bound-misattributed` | `key-bound-misattributed` | A later co-signature inherits the earlier signature's bound (W8). |
| `neg-key-bound-misattributed-rendering` | `key-bound-misattributed` | The co-signer is given the first signature's bound (W8). |
| `neg-key-event-bundle-version-missing` | `envelope-shape` | A key-event bundle with no bundleVersion; it must carry the fixed bundle version. |
| `neg-key-event-bundle-version` | `envelope-shape` | A key-event bundle with an earlier version string; it must carry the fixed bundle version. |
| `neg-key-event-envelope-not-object` | `envelope-shape` | Design 8: the key event's envelope is a string; envelope-shape, as in a registration bundle (key-event-signatures is for a signature list of another length). |
| `neg-key-event-evidence-type` | `evidence-shape` | Design 8: the key event's first evidence has a removed type; an evidence fault keeps its own code. |
| `neg-key-event-evidence-wrong-target-in-result` | `evidence-wrong-target` | Design 8: the only fault is in the key event: its first evidence names another signature digest. The verification reports the evidence's own code, evidence-wrong-target; a valid result is claimed anyway. |
| `neg-key-event-evidence-wrong-target` | `evidence-wrong-target` | Design 8: the key event's first evidence names another signature digest. |
| `neg-key-event-extra-key` | `envelope-shape` | Design 10 step 1: the key-event bundle has a key its shape does not list. |
| `neg-key-event-ignored` | `key-event-ignored` | A compromise event covering the bound is ignored; signer still `trusted` (W10). |
| `neg-key-event-payload-base64` | `envelope-shape` | Design 8: the key event's payload is not base64; an envelope fault is envelope-shape, as in a registration bundle. |
| `neg-key-event-predicate-extra-key` | `key-event-shape` | Design 8 and 10 step 1: a signed retirement whose predicate carries an extra key. The key-event predicate is closed, so the event is key-event-shape and is never applied. |
| `neg-key-event-retired-with-successor` | `key-event-shape` | Design 8 and 10 step 1: a signed retirement whose predicate carries successorPublicKeyHex, which belongs only to a rotation. The key-event predicate is closed, so the event is key-event-shape and is never applied. |
| `neg-key-event-shape` | `key-event-shape` | Compromise event without its claimed start. |
| `neg-key-event-statement-duplicate-key` | `duplicate-key` | Design 8: the key event's signed statement repeats a key (signed as written); a repeated key is duplicate-key, in a key event's statement as in a registration statement. |
| `neg-key-event-statement-type` | `key-event-shape` | Design 8: the key event's statement has a statement _type that is not in-toto's. |
| `neg-key-event-subject-digest-not-object` | `key-event-shape` | Design 8: the key event's statement has a subject digest that is a number. |
| `neg-key-event-subject-mismatch` | `key-event-shape` | B3: the event's keyid hint names the creator key but its subject digest names another key. |
| `neg-key-event-successor-not-hex` | `key-event-shape` | Design 8: a rotation whose successorPublicKeyHex is not hexadecimal. |
| `neg-key-event-two-signatures` | `key-event-signatures` | F1 (review case): a foreign signature prepended to a valid K-signed rotation. |
| `neg-late-rotation-erases-chain` | `key-event-ignored` | D2 (review case): a much later second rotation disputes the honest chain; the successor reported untrusted. |
| `neg-local-register-agent-notice` | `notice-missing` | Illustrative description missing one complete required notice: local-register-agent-notice. |
| `neg-local-register-limit-notice` | `notice-missing` | Illustrative description missing one complete required notice: local-register-limit-notice. |
| `neg-local-verify-order-notice` | `notice-missing` | Illustrative description missing one complete required notice: local-verify-order-notice. |
| `neg-log-time-claimed` | `log-time-claimed` | Rekor v2 placeholder that claims a time. |
| `neg-mcp-agent-notice` | `notice-missing` | Illustrative description missing one complete required notice: mcp-agent-notice. |
| `neg-mcp-tool-shape` | `mcp-tool-shape` | Registration tool declared closed-world and idempotent. |
| `neg-nonce-invalid` | `nonce-invalid` | All-zero nonce. |
| `neg-nonce-reused` | `nonce-reused` | Nonce reused across two registrations (W4). |
| `neg-notice-missing` | `notice-missing` | Rendering without the three fixed sentences. |
| `neg-opening-nonce-all-zero` | `nonce-invalid` | All-zero catalogue opening nonce (CD-B2). |
| `neg-opening-nonce-bad-hex` | `nonce-invalid` | Non-hex characters in catalogue opening nonce (CD-B2). |
| `neg-opening-nonce-long` | `nonce-invalid` | 33-byte catalogue opening nonce (CD-B2). |
| `neg-opening-nonce-reused-predicate` | `nonce-reused` | Catalogue opening reuses `predicate.nonce` as `R` (CD-B2). |
| `neg-opening-nonce-short` | `nonce-invalid` | 31-byte catalogue opening nonce (CD-B2). |
| `neg-opening-nonce-trailing-newline` | `nonce-invalid` | Trailing newline in catalogue opening nonce (CD-B2). |
| `neg-opening-nonce-uppercase` | `nonce-invalid` | Uppercase hex in catalogue opening nonce (CD-B2). |
| `neg-order-bundle-then-key-event` | `result-mismatch` | Design 10 step 1: the bundle's evidence 1 has an out-of-range signature index and the key event's payload is not base64; the bundle is read first, so a verifier reports evidence-shape, and the checker, given a claimed result, `result-mismatch`. A result is claimed anyway. |
| `neg-order-imprint-then-wrong-target` | `tsa-imprint-mismatch` | Design 10 step 1: evidence 0 is a real token whose imprint has one byte flipped, and evidence 1 names another signature digest; evidence 0 is refused first, so only tsa-imprint-mismatch is reported, not evidence 1's wrong target. |
| `neg-order-key-event-envelope-then-late` | `envelope-shape` | Design 10 step 1: the bundle's only fault is a placeholder bound past 9999 and the key event's payload is not base64; the key event is reported. A result is claimed anyway. |
| `neg-order-key-event-then-late` | `evidence-wrong-target` | Design 10 step 1: the bundle's only fault is a placeholder bound past 9999 (a late refusal) and the key event's evidence names another signature digest; the late refusal comes after every key-event fault. A result is claimed anyway. |
| `neg-order-shape-then-wrong-target` | `evidence-shape` | Design 10 step 1: evidence 0's signature index is out of range and evidence 1 names another signature digest; evidence 0 is reported. |
| `neg-order-target-before-root` | `evidence-wrong-target` | Design 10 step 1: evidence 1 names another signature digest and its root names another kind; the target is checked before the root, so only evidence-wrong-target is reported. |
| `neg-order-target-before-token` | `evidence-wrong-target` | Design 10 step 1: evidence 1 names another signature digest and its nonce does not match its request; within one evidence the target is checked first, so only evidence-wrong-target is reported. |
| `neg-order-wrong-target-then-shape` | `evidence-wrong-target` | Design 10 step 1: evidence 0 names another signature digest and evidence 1's signature index is out of range; evidence 0 is reported. |
| `neg-ordering-claim` | `ordering-claim` + `rendering-unlisted-line` | Two registrations' times presented as an order (S8). |
| `neg-ots-4097-steps` | `evidence-shape` | Design 6.2 OpenTimestamps limits: 4,097 operations plus attestations. |
| `neg-ots-above-checkpoint-invalid` | `result-mismatch` | A lone attestation above the checkpoint is reported invalid instead of insufficient-confirmations. |
| `neg-ots-attestation-payload-trailing` | `evidence-shape` | Design 6.2 OpenTimestamps limits: A Bitcoin attestation payload with a byte after its height. |
| `neg-ots-bound-from-lowest-height` | `result-mismatch` | The bound is taken from the lowest qualifying height (3), not the earliest block time (header 5). |
| `neg-ots-first-attestation-only` | `quorum-miscount` | Only the first attestation is evaluated, so the deep one after it is ignored. |
| `neg-ots-fork-in-fork` | `evidence-shape` | Design 6.2 OpenTimestamps limits: A fork branch that begins with another fork. |
| `neg-ots-height-varuint-too-long` | `evidence-shape` | Design 6.2 OpenTimestamps limits: A Bitcoin attestation height written in ten bytes (varuints are read up to nine). |
| `neg-ots-message-4097-bytes-append` | `evidence-shape` | Design 6.2 OpenTimestamps limits: An append that makes the message 4,097 bytes. |
| `neg-ots-message-4097-bytes-prepend` | `evidence-shape` | Design 6.2 OpenTimestamps limits: A prepend that makes the message 4,097 bytes. |
| `neg-ots-nbits-sign-bit-accepted` | `quorum-miscount` | The sign bit of nBits is ignored, so header 2 passes proof of work and the attestation is reported valid. |
| `neg-ots-no-bitcoin-attestation` | `evidence-shape` | Design 6.2: a proof whose only attestation is of an unknown kind (neither Bitcoin nor pending). |
| `neg-ots-path-257-operations` | `evidence-shape` | Design 6.2 OpenTimestamps limits: A path of 257 operations. |
| `neg-ots-shallow-blocks-deep` | `quorum-miscount` | Draft-5 rule before this change: a too-recent attestation beside a deep one is reported insufficient-confirmations. |
| `neg-ots-shallow-wrong-merkle-insufficient` | `result-mismatch` | The depth is checked before the Merkle root, so a too-recent attestation with a wrong Merkle root is reported insufficient-confirmations. |
| `neg-ots-trailing-bytes` | `evidence-shape` | Design 6.2 OpenTimestamps limits: A byte after the end of the proof. |
| `neg-ots-unsupported-op` | `evidence-shape` | Design 6.2 OpenTimestamps limits: A hexlify operation (0xf3), which is not supported. |
| `neg-ots-wrong-target-before-operations` | `evidence-wrong-target` | Design 6.2: a proof for another digest whose operations are also malformed (a hexlify operation); the file digest is checked first. |
| `neg-pending-counted` | `pending-counted` | A pending proof that states a block time. |
| `neg-placeholder-accuracy-late` | `result-mismatch` | Design 6.2: a placeholder's accuracySeconds is -1 and the next evidence's nonce differs from its request's; the nonce fault is reported, because an accuracy that is not a count is refused only after every other fault of the evidence list. A valid result is claimed anyway. |
| `neg-placeholder-accuracy-minus-zero` | `evidence-shape` | Design 6.2: a placeholder's accuracySeconds is -0, so the verification is evidence-shape. A valid result is claimed anyway. |
| `neg-placeholder-bound-past-9999-simulated` | `evidence-shape` | Design 6.2 step 11: with a simulated result the placeholder's bound is computed, and one past 9999-12-31T23:59:59Z makes the verification evidence-shape. A result is claimed anyway. |
| `neg-placeholder-certificate-sha256-missing` | `evidence-shape` | Design 6.2: a placeholder RFC 3161 evidence whose signerCertificate has no sha256. |
| `neg-placeholder-certificate-sha256-not-string` | `evidence-shape` | Design 6.2: a placeholder RFC 3161 evidence whose signerCertificate has a sha256 that is a number. |
| `neg-placeholder-labelled-real` | `placeholder-unlabelled` | Design 6.2: placeholder data (a token and notice starting PLACEHOLDER) labelled `placeholder: false`; the labels are read before any file the root names, so the missing root certificate is never reported. |
| `neg-placeholder-not-boolean` | `evidence-shape` | Design 6.2: an evidence's placeholder is 1, not a boolean. |
| `neg-placeholder-notice-missing` | `evidence-shape` | Design 6.2: a placeholder evidence with no notice. A field that is absent or of the wrong type is malformed (evidence-shape), not mislabelled. |
| `neg-placeholder-notice-not-string` | `evidence-shape` | Design 6.2: a placeholder evidence with a notice that is a number. A field that is absent or of the wrong type is malformed (evidence-shape), not mislabelled. |
| `neg-placeholder-token-missing` | `evidence-shape` | Design 6.2: a placeholder evidence with no token. |
| `neg-placeholder-token-not-string` | `evidence-shape` | Design 6.2: a placeholder whose token is a number. |
| `neg-placeholder-unlabelled` | `placeholder-unlabelled` | Placeholder presented as a real token. |
| `neg-policy-accuracy-negative` | `result-mismatch` | Policy: a root's accuracySeconds -1. A policy number is a plain integer in its range, so the policy is refused. |
| `neg-policy-accuracy-over-max` | `result-mismatch` | Policy: a root's accuracySeconds 2^53. A policy number is a plain integer in its range, so the policy is refused. |
| `neg-policy-checkpoint-height-over-max` | `result-mismatch` | Policy bound: checkpoint 2^53, one past the largest accepted; the policy is refused. |
| `neg-policy-extra-key` | `result-mismatch` | Design 10: the policy has a key its shape does not list; the policy is refused. |
| `neg-policy-header-file-empty` | `result-mismatch` | Design 10: the policy's a root's headerFile is empty; the policy is refused. |
| `neg-policy-header-file-not-string` | `result-mismatch` | Design 10: the policy's a root's headerFile is a number; the policy is refused. |
| `neg-policy-lookback-minus-zero` | `result-mismatch` | Policy: compromiseLookbackSeconds -0. A policy number is a plain integer in its range, so the policy is refused. |
| `neg-policy-min-confirmations-over-max` | `result-mismatch` | Policy bound: minConfirmations 2^53, one past the largest accepted; the policy is refused. |
| `neg-policy-min-confirmations-zero` | `result-mismatch` | Draft-4 review: minConfirmations 0 would admit headers forged above the checkpoint; the policy is refused. |
| `neg-policy-negative-lookback` | `result-mismatch` | Draft-4 review: a negative compromise look-back is refused. |
| `neg-policy-number-exponent` | `result-mismatch` | Policy: quorum written 2e0, a number with an exponent. A policy number is a plain integer in its range, so the policy is refused. |
| `neg-policy-quorum-minus-zero` | `result-mismatch` | Policy: quorum -0. A policy number is a plain integer in its range, so the policy is refused. |
| `neg-policy-quorum-over-max` | `result-mismatch` | Policy bound: quorum 2^53, one past the largest accepted; the policy is refused. |
| `neg-policy-revocation-anchor-not-hex` | `result-mismatch` | Design 10: the policy's a revocationData entry's anchorSha256 is not 64 hex digits; the policy is refused. |
| `neg-policy-revocation-data-not-list` | `result-mismatch` | Design 10: the policy's revocationData is an object, not a list; the policy is refused. |
| `neg-policy-revocation-entry-not-object` | `result-mismatch` | Design 10: the policy's a revocationData entry is a number; the policy is refused. |
| `neg-policy-revocation-extra-key` | `result-mismatch` | Design 10: a policy revocationData entry has a key its shape does not list; the policy is refused. |
| `neg-policy-revocation-not-object` | `result-mismatch` | Design 10: the policy's a revocation is a number; the policy is refused. |
| `neg-policy-revocation-source-not-string` | `result-mismatch` | Design 10: the policy's a revocationData entry's source is a number; the policy is refused. |
| `neg-policy-root-anchor-not-hex` | `result-mismatch` | Design 10: the policy's a root's anchorSha256 is not 64 hex digits; the policy is refused. |
| `neg-policy-root-certificate-not-string` | `result-mismatch` | Design 10: the policy's a root's rootCertificate is a number; the policy is refused. |
| `neg-policy-root-extra-key` | `result-mismatch` | Design 10: a policy root has a key its shape does not list; the policy is refused. |
| `neg-policy-root-group-empty` | `result-mismatch` | Design 10: the policy's a root's independenceGroup is empty; the policy is refused. |
| `neg-policy-root-group-not-string` | `result-mismatch` | Design 10: the policy's a root's independenceGroup is null; the policy is refused. |
| `neg-policy-root-kind-empty` | `result-mismatch` | Design 10: the policy's a root's kind is empty; the policy is refused. |
| `neg-policy-root-kind-not-string` | `result-mismatch` | Design 10: the policy's a root's kind is a number; the policy is refused. |
| `neg-policy-time-roots-not-list` | `result-mismatch` | Design 10: the policy's timeRoots is a number; the policy is refused. |
| `neg-policy-time-trailing-newline` | `result-mismatch` | Policy: verificationTime followed by a line feed; nothing may follow the Z, so the policy is refused. |
| `neg-policy-trusted-keys-not-list` | `result-mismatch` | Design 10: the policy's trustedKeys is null; the policy is refused. |
| `neg-possession-extra-key` | `statement-shape` | Design 4: the signed statement has a possession entry with an extra key. |
| `neg-possession-mismatch` | `possession-mismatch` | Possession digest not computed from the content. |
| `neg-predicate-type` | `predicate-type` | Draft-2 predicate type. |
| `neg-profile-mismatch` | `profile-mismatch` | Registered profile differs from the report's. |
| `neg-provenance-shape` | `provenance-shape` | Implementation commit is not an object id (B10). |
| `neg-public-key-extra-key` | `envelope-shape` | Design 10 step 1: a listed public key has a key its shape does not list. |
| `neg-public-key-hex-invalid` | `envelope-shape` | Design 10 step 2: a public key whose publicKeyHex is not hexadecimal. |
| `neg-public-key-hex-null` | `envelope-shape` | Design 10 step 2: a public key whose publicKeyHex is null. |
| `neg-public-key-keyid-object` | `envelope-shape` | Design 10 step 2: a public key whose keyid is an object. |
| `neg-public-keys-not-list` | `envelope-shape` | Design 10 step 2: a bundle with a publicKeys that is an object. |
| `neg-quorum-miscount` | `quorum-miscount` | The Rekor entry, which has no time, counted as a fourth root. |
| `neg-quorum-same-anchor` | `quorum-miscount` | Two tokens under one CA counted as two roots (W3). |
| `neg-real-33-certificates` | `evidence-shape` | Design 6.2 step 6: 33 entries in the certificates field (the TSA certificate and 32 copies of the test root certificate), one past the limit. |
| `neg-real-decoy-malformed-oid-refuses` | `evidence-shape` | Design 6.2 step 6: The test root certificate with a non-minimal OID in its outer signatureAlgorithm, inserted first in the unsigned certificates field. Every entry must be a well-formed certificate, so anyone who can edit the token refuses it this way. |
| `neg-real-decoy-unparseable-refuses` | `evidence-shape` | Design 6.2 step 6: An entry that is not a certificate, SEQUENCE { INTEGER 0 }, inserted first in the unsigned certificates field. Every entry must be a well-formed certificate, so anyone who can edit the token refuses it this way. |
| `neg-real-evidence-extra-key` | `evidence-shape` | Design 10 step 1: a real evidence has a key its shape does not list; every object is closed. |
| `neg-real-expired-intermediate-accepted` | `quorum-miscount` | D4 (review case): TSA certificate under an intermediate that expired in 2021. The token is reported valid anyway. |
| `neg-real-fractional-high-rounded-early` | `result-mismatch` | Design 6.2 step 11: whole seconds added and one second added for any fraction, one second early. |
| `neg-real-fractional-long-fraction-truncated` | `result-mismatch` | Design 6.2 step 11: the genTime fraction cut to nine digits before rounding, one second early. |
| `neg-real-fractional-low-rounded-per-part` | `result-mismatch` | Design 6.2 step 11: genTime and accuracy rounded up separately, one second late. |
| `neg-real-header-file-missing-pending` | `evidence-shape` | Design 10 step 1: the proof is pending, and the header file it would need does not exist; the file is read before the evidence's own checks, so the verification is evidence-shape. A valid result is claimed anyway. |
| `neg-real-header-file-missing-wrong-target` | `evidence-shape` | Design 10 step 1: the proof's file digest has one byte flipped, and the header file does not exist; the file is read before the evidence's own checks, so the verification is evidence-shape. A valid result is claimed anyway. |
| `neg-real-issued-by-end-entity-accepted` | `quorum-miscount` | D4 (review case): TSA certificate issued by an end-entity (CA:FALSE) certificate. The token is reported valid anyway. |
| `neg-real-labelled-placeholder` | `placeholder-unlabelled` | Design 6.2: a real token labelled placeholder: true. |
| `neg-real-notice-not-string` | `evidence-shape` | Design 6.2: a real evidence whose notice is a number. |
| `neg-real-ots-forked-headers` | `quorum-miscount` | D3 (review case): headers re-mined on the pinned first header at easy difficulty, attested time 2001-01-01; reported valid anyway. |
| `neg-real-ots-other-chain` | `quorum-miscount` | Header file that does not contain the attested block; the proof is reported valid anyway. |
| `neg-real-ots-wrong-target` | `evidence-wrong-target` | A real-format proof for another digest. |
| `neg-real-policy-no-header-file` | `evidence-shape` | Design 10 step 1: the root an evidence names has no headerFile; like a file that cannot be read, the verification is evidence-shape. A valid result is claimed anyway. |
| `neg-real-policy-no-root-certificate` | `evidence-shape` | Design 10 step 1: the root an evidence names has no rootCertificate; like a file that cannot be read, the verification is evidence-shape. A valid result is claimed anyway. |
| `neg-real-root-certificate-missing` | `evidence-shape` | Design 10 step 1: the root certificate file the TSA evidence needs does not exist; the verification is refused, and the result is claimed anyway. |
| `neg-real-root-certificate-missing-imprint` | `evidence-shape` | Design 10 step 1: the token's imprint has one byte flipped, and the root certificate file does not exist; the file is read before the evidence's own checks, so the verification is evidence-shape. A valid result is claimed anyway. |
| `neg-real-root-extra-key` | `root-not-anchored` | Design 10 step 1: a real evidence's root has a key its shape does not list; every object is closed. |
| `neg-real-root-not-pinned` | `quorum-miscount` | Pinned root file does not hash to the anchor; the token is reported valid anyway. |
| `neg-real-two-faults-header-then-imprint` | `evidence-shape` | Design 10 step 1: evidence 0's header file does not exist and evidence 1 has a wrong imprint; evidence 0 is refused first, as evidence-shape. A valid result is claimed anyway; the checker reports `evidence-shape`. |
| `neg-real-two-faults-imprint-then-header` | `result-mismatch` | Design 10 step 1: evidence 0 has a wrong imprint and evidence 1's header file does not exist; evidence 0 is refused first (tsa-imprint-mismatch), so evidence 1's file is never read. A valid result is claimed anyway; the checker reports `result-mismatch`. |
| `neg-real-two-faults-imprint-then-wrong-digest` | `tsa-imprint-mismatch` | Design 10 step 1: evidence 0 has a wrong imprint and evidence 1 a proof for another digest; evidence 0 is refused first, so only its code is reported. |
| `neg-real-witness-two-faults-imprint-then-root` | `result-mismatch` | Design 10 step 1: in a witness bundle, evidence 0 has a wrong imprint and evidence 1's root certificate file does not exist; evidence 0 is refused first (tsa-imprint-mismatch), so evidence 1's file is never read. Simulated; a valid result is claimed anyway, and the checker reports `result-mismatch`. |
| `neg-real-witness-two-faults-root-then-imprint` | `evidence-shape` | Design 10 step 1: in a witness bundle, evidence 0's root certificate file does not exist and evidence 1 has a wrong imprint; evidence 0 is refused first, as evidence-shape. Simulated; a valid result is claimed anyway, and the checker reports `evidence-shape`. |
| `neg-real-wrong-target-root-certificate-missing` | `result-mismatch` | Design 10 step 1: evidence 0 names another signature digest, and the root certificate file it would need does not exist; the target is checked first, so a verifier reports evidence-wrong-target, not the file. A valid result is claimed anyway; the checker reports `result-mismatch`. |
| `neg-reference-jump-transposed` | `reference-mismatch` | Two characters two apart swapped: Luhn mod 32 gives them the same weight, so the check character misses it and only the bundle comparison catches it. |
| `neg-reference-letter-U` | `reference-shape` | U is not in the alphabet. |
| `neg-reference-look-alike-I` | `reference-shape` | Look-alike I is not in the alphabet. |
| `neg-reference-look-alike-L` | `reference-shape` | Look-alike L is not in the alphabet. |
| `neg-reference-look-alike-O` | `reference-shape` | Look-alike O is not in the alphabet. |
| `neg-reference-lower-case` | `reference-shape` | Lower case: only the canonical upper-case form is accepted. |
| `neg-reference-no-prefix` | `reference-shape` | Prefix missing. |
| `neg-reference-other-statement` | `reference-mismatch` | A valid reference, but of another statement. |
| `neg-reference-too-long` | `reference-shape` | One character too many. |
| `neg-reference-too-short` | `reference-shape` | One character missing. |
| `neg-reference-trailing-newline` | `reference-shape` | A trailing newline: the pattern is matched in full. |
| `neg-reference-transposed` | `reference-check` | Two adjacent characters swapped. |
| `neg-reference-wrong-check` | `reference-check` | The check character is off by one. |
| `neg-reference-wrong-prefix` | `reference-shape` | Unknown version prefix tw2-. |
| `neg-rekor-body-not-object` | `evidence-shape` | Design 6.2: the rekor-v2 evidence's rekorV2 is a number, not an object holding logIndex. |
| `neg-rekor-log-index-missing` | `evidence-shape` | Design 6.2: the rekor-v2 evidence has no logIndex; logIndex is a required integer from 0 to 2^63 - 1. |
| `neg-rekor-log-index-negative` | `evidence-shape` | Design 6.2: the rekor-v2 evidence has logIndex -1; logIndex is a required integer from 0 to 2^63 - 1. |
| `neg-rekor-log-index-over-max` | `evidence-shape` | Design 6.2: the rekor-v2 evidence has logIndex 2^63; logIndex is a required integer from 0 to 2^63 - 1. |
| `neg-rekor-log-index-string` | `evidence-shape` | Design 6.2: the rekor-v2 evidence has logIndex "0", a string; logIndex is a required integer from 0 to 2^63 - 1. |
| `neg-rendering-reference-mismatch` | `reference-mismatch` | A rendering shows the reference of another statement. |
| `neg-rendering-unlisted-line` | `rendering-unlisted-line` | A harmless line outside the template list is still refused. |
| `neg-rendering-witness-misattributed` | `key-bound-misattributed` | The "Witnessed:" line gives the direct TSA A token's bound instead of the witness's. |
| `neg-rendering-witness-missing` | `notice-missing` | The rendering of a result with a counted witness leaves out its "Witnessed:" line. |
| `neg-rendering-witness-without-witness` | `key-bound-misattributed` | A "Witnessed:" line in the rendering of a result that has no witness evidence. |
| `neg-renewal-of-itself` | `evidence-shape` | Design 6.6: evidence 1 names its own token as the token it renews. A renewal must name another evidence, so this is evidence-shape. |
| `neg-renewal-wrong-target` | `evidence-wrong-target` | Renewal whose target digest is not the renewed token's bytes. |
| `neg-report-digest` | `report-digest` | The link names a different report body. |
| `neg-result-mismatch` | `result-mismatch` | An outcome value outside the closed list. |
| `neg-result-with-foreign-signature` | `key-event-signatures` | F1: a result whose event files include the copy with a prepended foreign signature; the copy is a named rejection. |
| `neg-retired-key-rotates` | `key-event-ignored` | D1 (review case): the thief's key reported trusted after a retired key's rotation. |
| `neg-retired-key-rotates-same-time` | `key-event-ignored` | D1 (review case): equal proved times; the thief's key reported trusted. |
| `neg-revocation-by-root` | `result-mismatch` | D5 (review case): one revoked TSA certificate invalidates every TSA under the same root. |
| `neg-revocation-ignored` | `result-mismatch` | A key-compromise revocation ignored. |
| `neg-root-array` | `root-not-anchored` | Design 6.2: an evidence's root is an array, not an object naming an anchor. |
| `neg-root-extra-key` | `root-not-anchored` | Design 10 step 1: an evidence's root (a producer-written label) has a key its shape does not list; every object is closed. |
| `neg-root-kind-not-string` | `root-not-anchored` | Design 6.2: an evidence's root kind is a number. |
| `neg-root-missing` | `root-not-anchored` | Design 6.2: an evidence's root is missing, not an object naming an anchor. |
| `neg-root-not-anchored` | `root-not-anchored` | Root named by a producer-written label instead of a trust anchor (W3). |
| `neg-root-string` | `root-not-anchored` | Design 6.2: an evidence's root is a string, not an object naming an anchor. |
| `neg-rotation-hijack` | `key-event-ignored` | B1: the thief's successor key reported `trusted`. |
| `neg-signature-empty-wrong-target` | `evidence-wrong-target` | Design 10: the signature is empty, so it does not verify and every evidence names another signature digest. A signature that does not verify is reported only when nothing else is wrong. |
| `neg-signature-extra-key` | `envelope-shape` | Design 10 step 1: a DSSE signature has a key its shape does not list; every object is closed. |
| `neg-signature-index-fraction` | `envelope-shape` | Design 10 step 1: an evidence's target signatureIndex is written 0.0; a number with a fraction makes the bundle not strict JSON. |
| `neg-signature-index-minus-zero` | `evidence-shape` | Design 10 step 1: an evidence's target signatureIndex is -0. |
| `neg-signature-index-out-of-range` | `evidence-shape` | Target names a signature the envelope does not have. |
| `neg-signature-invalid` | `signature-invalid` | Claimed time edited after signing. |
| `neg-signature-keyid-missing` | `envelope-shape` | Design 10 step 2: a DSSE signature with no keyid. |
| `neg-signature-keyid-number` | `envelope-shape` | Design 10 step 2: a DSSE signature whose keyid is a number. |
| `neg-signer-certificate-extra-key` | `evidence-shape` | Design 10 step 1: a placeholder token's signerCertificate has a key its shape does not list. |
| `neg-simulated-unmarked` | `simulated-unmarked` | D6 (review case): a rendering of a simulated result without the marker line. |
| `neg-simulated-without-placeholder` | `result-mismatch` | Design 10: a result for a bundle with only real evidence claims `simulated: true`. With no placeholder evidence read, the result is not simulated, even when one was asked for. |
| `neg-single-verdict` | `single-verdict` | Adds a single 'authentic' verdict. |
| `neg-statement-digest` | `statement-digest` | The link names a different statement. |
| `neg-statement-duplicate-key` | `duplicate-key` | Design 10 step 1: the signed statement repeats a key; parsed strictly, it is duplicate-key. |
| `neg-statement-implementation-name-number` | `provenance-shape` | Design 4: the signed statement has an implementation name that is a number. |
| `neg-statement-no-implementation` | `provenance-shape` | Design 4: the signed statement has no implementation. |
| `neg-statement-no-nonce` | `nonce-invalid` | Design 4: the signed statement has no nonce. |
| `neg-statement-no-predicate-type` | `predicate-type` | Design 4: the signed statement has no predicateType. |
| `neg-statement-no-spec-commit` | `provenance-shape` | Design 4: the signed statement has no specCommit. |
| `neg-statement-shape` | `statement-shape` | Unknown predicate field. |
| `neg-subject-extra-key` | `statement-shape` | Design 4: the signed statement has a subject with a key its shape does not list. |
| `neg-subject-mismatch` | `subject-mismatch` | Links the candidate's digest instead of the registered reference. |
| `neg-subject-name-missing` | `statement-shape` | Design 4: the signed statement has a subject with no name. |
| `neg-subject-name-number` | `statement-shape` | Design 4: the signed statement has a subject name that is a number. |
| `neg-subject-name` | `subject-name` | A path as subject name. |
| `neg-subject-unsupplied-match` | `result-mismatch` | Reports `match` without the file (W6b). |
| `neg-target-extra-key` | `evidence-shape` | Design 10 step 1: an evidence's target has a key its shape does not list; every object is closed. |
| `neg-target-sha256-not-hex` | `evidence-shape` | Design 6.2: an evidence's target sha256 is not 64 hexadecimal digits. |
| `neg-target-sha256-number` | `evidence-shape` | Design 6.2: an evidence's target sha256 is a number. |
| `neg-time-evidence-missing` | `envelope-shape` | Design 10 step 1: a bundle with no timeEvidence; the bundle's own structure is envelope-shape. |
| `neg-time-evidence-not-list` | `envelope-shape` | Design 10 step 1: a bundle with a timeEvidence that is an object; the bundle's own structure is envelope-shape. |
| `neg-time-fraction` | `evidence-shape` | A placeholder genTime with a fraction of a second; a time is exactly YYYY-MM-DDTHH:MM:SSZ with ASCII digits, so the evidence is malformed. |
| `neg-time-in-statement` | `time-in-statement` | A 'provedAt' written by the registrant. |
| `neg-time-lowercase-t` | `evidence-shape` | A placeholder genTime with a lowercase t; a time is exactly YYYY-MM-DDTHH:MM:SSZ with ASCII digits, so the evidence is malformed. |
| `neg-time-non-ascii-digits` | `evidence-shape` | A placeholder genTime written with Arabic-Indic digits; a time is exactly YYYY-MM-DDTHH:MM:SSZ with ASCII digits, so the evidence is malformed. |
| `neg-trust-by-hint` | `key-identity-by-hint` | B3: the policy lists trusted keys by their 64-bit keyid. |
| `neg-trust-without-quorum` | `trust-without-quorum` | S1: trust after a key event decided on one source. |
| `neg-tsa-accuracy-past-9999-expired` | `evidence-shape` | Design 6.2 step 11: the token's bound is one second past 9999-12-31T23:59:59Z and its TSA certificate has expired at the verification time, with no renewal. The cap is checked first, so the verification is evidence-shape, not expired-unrenewed; a valid result is claimed anyway. |
| `neg-tsa-accuracy-past-9999` | `evidence-shape` | Design 6.2 step 11: the token's accuracy puts notAfter one second past 9999-12-31T23:59:59Z, so the verification is evidence-shape; a valid result is claimed anyway. |
| `neg-tsa-eku-invalid` | `tsa-eku-invalid` | Re-signed by a TSA certificate whose timeStamping EKU is not critical. |
| `neg-tsa-ess-hash-params` | `tsa-signing-cert-mismatch` | Design 6.2 step 3: a token re-signed so that its first ESSCertIDv2 names SHA-384 with INTEGER parameters (the hash itself is right; openssl ts -verify accepts it). A malformed ESSCertIDv2 binds no certificate, so no signer is found. |
| `neg-tsa-ess-trailing-element` | `tsa-signing-cert-mismatch` | Design 6.2 step 3: a token re-signed so that its first ESSCertIDv2 has an extra NULL after the hash (the hash itself is right). A malformed ESSCertIDv2 binds no certificate, so no signer is found. |
| `neg-tsa-gentime-fraction-4300-digits` | `tsa-signature-invalid` | Design 6.2: genTime has a fraction of 4,300 digits, read like a short one; the TSTInfo was changed after signing, so the token is refused for its signature. |
| `neg-tsa-gentime-fraction-4301-digits` | `tsa-signature-invalid` | Design 6.2: genTime has a fraction of 4,301 digits, read like a short one; the TSTInfo was changed after signing, so the token is refused for its signature. |
| `neg-tsa-imprint-mismatch` | `tsa-imprint-mismatch` | A real token over another digest (the statement bytes). |
| `neg-tsa-nonce-mismatch` | `tsa-nonce-mismatch` | Token nonce differs from the request nonce: a possibly replayed response. |
| `neg-tsa-policy-arc-4300-digits` | `tsa-signature-invalid` | Design 6.2: TSTInfo.policy is 2.999.<4,300 nines>, read like a short OID; the TSTInfo was changed after signing, so the token is refused for its signature. |
| `neg-tsa-policy-arc-4301-digits` | `tsa-signature-invalid` | Design 6.2: TSTInfo.policy is 2.999.<4,301 nines>, read like a short OID; the TSTInfo was changed after signing, so the token is refused for its signature. |
| `neg-tsa-request-certreq-false` | `evidence-shape` | Design 6.2 RFC 3161 requests: A request with certReq explicitly FALSE, which DER forbids for a DEFAULT value. |
| `neg-tsa-request-empty-string` | `evidence-shape` | Design 6.2 RFC 3161 requests and hash parameters: An empty request string, which is a request that cannot be read, not an absent one. |
| `neg-tsa-request-extensions-empty` | `evidence-shape` | Design 6.2 RFC 3161 requests and hash parameters: A request with an empty extensions field. |
| `neg-tsa-request-hash-params` | `evidence-shape` | Design 6.2 RFC 3161 requests: A request whose hash AlgorithmIdentifier has parameters other than NULL. |
| `neg-tsa-request-imprint-algorithm` | `tsa-nonce-mismatch` | Design 6.2 RFC 3161 requests and hash parameters: A request naming SHA-384 for the same digest bytes, so its imprint algorithm differs from the token's. |
| `neg-tsa-request-misordered` | `evidence-shape` | Design 6.2 RFC 3161 requests: A request with certReq before the nonce. |
| `neg-tsa-request-no-nonce` | `tsa-nonce-mismatch` | Design 6.2 RFC 3161 requests: A request without a nonce. |
| `neg-tsa-request-nonce-non-minimal` | `evidence-shape` | Design 6.2 RFC 3161 requests and hash parameters: A request whose nonce INTEGER has a superfluous leading zero byte. |
| `neg-tsa-request-policy-non-minimal` | `evidence-shape` | Design 6.2 RFC 3161 requests: A request whose reqPolicy OID has a non-minimal sub-identifier. |
| `neg-tsa-request-version-2` | `evidence-shape` | Design 6.2 RFC 3161 requests and hash parameters: A request with version 2. |
| `neg-tsa-signature-invalid` | `tsa-signature-invalid` | genTime edited after signing: messageDigest no longer matches. |
| `neg-tsa-signer-key-2048-bits` | `tsa-signature-invalid` | Design 6.2 (D7): the signer certificate's RSA key has a 2,048-bit modulus, the smallest used, so the token's signature is checked, and it is not valid. |
| `neg-tsa-signer-key-8192-bits` | `tsa-signature-invalid` | Design 6.2 (D7): the signer certificate's RSA key has an 8,192-bit modulus, the largest used, so the token's signature is checked, and it is not valid. |
| `neg-tsa-signer-key-exponent-2-32-minus-1` | `tsa-signature-invalid` | Design 6.2 (D7): the signer certificate's RSA key has the exponent 2^32 - 1, the largest used, so the token's signature is checked, and it is not valid. |
| `neg-tsa-signer-key-exponent-3` | `tsa-signature-invalid` | Design 6.2 (D7): the signer certificate's RSA key has the exponent 3, the smallest used, so the token's signature is checked, and it is not valid. |
| `neg-tsa-signer-lookalike-only` | `tsa-signing-cert-mismatch` | Design 6.2 step 3: the TSA certificate is replaced by a copy with its last signature byte flipped. No certificate with the SignerInfo's issuer and serial has the hash the ESSCertID binds. |
| `neg-tsa-signer-wide-arc-eku` | `evidence-shape` | A valid token (openssl ts -verify OK) whose TSA certificate's extended key usage lists timeStamping and 2.25.<128-bit arc>. EKU purposes are decoded, so the entry is not a well-formed certificate and the token is refused. |
| `neg-tsa-signer-wide-arc-extension` | `evidence-shape` | A valid token (openssl ts -verify OK) whose TSA certificate carries a non-critical extension with OID 2.25.<128-bit arc>. An extnID is decoded and an arc of 2^64 or more is refused, so the entry is not a well-formed certificate and the token is refused. |
| `neg-tsa-signing-cert-mismatch` | `tsa-signing-cert-mismatch` | ESSCertIDv2 names another certificate (RFC 5816). |
| `neg-tsa-strict-der-decoy-dn-type` | `evidence-shape` | Design 6.2 strict DER: a decoy certificate placed first has a subject attribute type OID 55 80 03 (a sub-identifier starting with 0x80). The token is refused. |
| `neg-tsa-strict-der-decoy-serial` | `evidence-shape` | Design 6.2 strict DER: a decoy certificate placed first has a serial number with a superfluous leading zero byte. The token is refused. |
| `neg-tsa-strict-der-nesting-1000` | `evidence-shape` | Design 6.2 strict DER: an unsigned attribute holds 1,000 nested SEQUENCEs. The token is refused. |
| `neg-tsa-strict-der-nesting-56` | `evidence-shape` | Design 6.2 strict DER: an unsigned attribute holds 56 nested SEQUENCEs, so the innermost NULL is 65 levels below the outermost element, one past the limit. The token is refused. |
| `neg-tsa-strict-der-status` | `evidence-shape` | Design 6.2 strict DER: the PKIStatusInfo status INTEGER is written 02 02 00 00, not minimal. The token is refused. |
| `neg-tsa-strict-der-unsigned-boolean` | `evidence-shape` | Design 6.2 strict DER: an unsigned attribute holds the BOOLEAN 01, which DER writes only as 00 or FF. The token is refused. |
| `neg-tsa-structure-attribute-values-tag` | `evidence-shape` | Design 6.2 token structure: the first signed attribute's values are a TeletexString instead of a SET. |
| `neg-tsa-structure-content-type-missing` | `tsa-signature-invalid` | Design 6.2 token structure: the contentType signed attribute's OID is changed, so the contentType attribute is missing. |
| `neg-tsa-structure-digest-algorithm-set` | `evidence-shape` | Design 6.2 token structure: the first digestAlgorithms entry is a SET, not an AlgorithmIdentifier SEQUENCE. |
| `neg-tsa-structure-econtent-tag` | `evidence-shape` | Design 6.2 token structure: the eContent is a UTF8String instead of an OCTET STRING. |
| `neg-tsa-structure-ess-cert-id-tag` | `tsa-signing-cert-mismatch` | Design 6.2 token structure: the first ESSCertIDv2 is a private-class primitive instead of a SEQUENCE, so it binds no certificate. |
| `neg-tsa-structure-gentime-non-ascii` | `evidence-shape` | Design 6.2 token structure: a genTime byte is 0xE3, not an ASCII digit. |
| `neg-tsa-structure-message-digest-missing` | `tsa-signature-invalid` | Design 6.2 token structure: the messageDigest signed attribute's OID is changed, so the messageDigest attribute is missing. |
| `neg-tsa-structure-signed-attribute-tag` | `evidence-shape` | Design 6.2 token structure: the first signed attribute is a SET instead of a SEQUENCE. |
| `neg-tsa-structure-signeddata-version-4` | `evidence-shape` | Design 6.2 token structure: SignedData version 4; it must be 3. |
| `neg-tsa-structure-signerinfo-tag` | `tsa-signature-invalid` | Design 6.2 token structure: the only signerInfos entry is a context-tagged primitive instead of a SignerInfo SEQUENCE, so there is no SignerInfo. |
| `neg-tsa-structure-signerinfo-version-3` | `evidence-shape` | Design 6.2 token structure: SignerInfo version 3; with issuerAndSerialNumber it must be 1. |
| `neg-tsa-structure-status-2` | `evidence-shape` | Design 6.2 token structure: PKIStatusInfo status 2 (rejection); only 0 and 1 are granted. |
| `neg-tsa-structure-tstinfo-serial-tag` | `evidence-shape` | Design 6.2 token structure: the TSTInfo serialNumber is an ENUMERATED instead of an INTEGER. |
| `neg-tsa-structure-wrapper-tag` | `evidence-shape` | Design 6.2 token structure: the ContentInfo content wrapper tagged [2] instead of [0]. |
| `neg-tsa-token-hash-params` | `evidence-shape` | Design 6.2 RFC 3161 requests and hash parameters: A token whose SignerInfo digestAlgorithm (unsigned) has parameters other than NULL. |
| `neg-verification-material-extra-key` | `envelope-shape` | Design 10 step 1: verificationMaterial has a key its shape does not list; every object is closed. |
| `neg-verification-material-not-object` | `envelope-shape` | Design 10 step 2: a bundle with a verificationMaterial that is a list. |
| `neg-witness-65-nested` | `witness-shape` | Design 10 step 1: 64 witness evidences, the first holding one more in its witness bundle: 65 in all. |
| `neg-witness-authorship` | `authorship-claim` | Witness statement asserts the caller is the author. |
| `neg-witness-bundle-extra-key` | `witness-shape` | Design 10 step 1: a witness bundle has a key its shape does not list; witness-shape. |
| `neg-witness-bundle-not-object` | `witness-shape` | Design 6.2: a witness evidence whose bundle is a number; witness-shape, like any fault of the witness bundle. |
| `neg-witness-duplicate-data` | `a2a-shape` | Hosted request part restriction: witness-duplicate-data. |
| `neg-witness-empty-parts` | `a2a-shape` | Hosted request part restriction: witness-empty-parts. |
| `neg-witness-extra-text` | `content-on-wire` | Hosted request part restriction: witness-extra-text. |
| `neg-witness-extra-url` | `content-on-wire` | Hosted request part restriction: witness-extra-url. |
| `neg-witness-key-not-anchored-before-signature` | `root-not-anchored` | Design 6.2: a witness bundle whose key differs from root.anchorSha256 and whose witness signature is invalid; root-not-anchored is checked before verifying the witness signature. |
| `neg-witness-key-not-anchored` | `root-not-anchored` | Design 6.2: a witness bundle signed by another key than the evidence's root.anchorSha256; refused as root-not-anchored. |
| `neg-witness-mixed-part` | `a2a-shape` | Hosted request part restriction: witness-mixed-part. |
| `neg-witness-nested-signature-invalid` | `witness-shape` | Design 6.2: a witness bundle holds, after its own RFC 3161 evidence, a witness evidence whose statement signature does not verify; that is witness-shape at any depth. |
| `neg-witness-no-evidence` | `witness-shape` | Design 6.2: the witness bundle holds no time evidence at all. |
| `neg-witness-payload-not-base64` | `witness-shape` | Design 6.2: a witness payload that is not base64; a fault inside a witness bundle is witness-shape. |
| `neg-witness-payload-type` | `witness-shape` | Design 6.2: another witness payloadType; a fault inside a witness bundle is witness-shape. |
| `neg-witness-predicate-caller-empty-subject` | `witness-shape` | Design 19: the witness statement has a caller with an empty subject. |
| `neg-witness-predicate-caller-extra-key` | `witness-shape` | Design 19: the witness statement has a caller with an extra key. |
| `neg-witness-predicate-extra-key` | `witness-shape` | Design 19: the witness statement has a predicate key the shape does not list. |
| `neg-witness-predicate-not-shown` | `notice-missing` | Design 19: the witness statement has a notShown list without the five limits. |
| `neg-witness-predicate-presented-kind` | `witness-shape` | Design 19: the witness statement has a presentedKind other than the signature digest. |
| `neg-witness-predicate-received-at-bad-date` | `witness-shape` | Design 19: the witness statement has a receivedAt in the time format that names no date, 31 February. |
| `neg-witness-predicate-received-at-missing` | `witness-shape` | Design 19: the witness statement has no receivedAt. |
| `neg-witness-predicate-received-at` | `witness-shape` | Design 19: the witness statement has a receivedAt that is not a time. |
| `neg-witness-predicate-request-id-missing` | `witness-shape` | Design 19: the witness statement has no requestMessageId. |
| `neg-witness-predicate-request-id-number` | `witness-shape` | Design 19: the witness statement has a requestMessageId that is a number. |
| `neg-witness-predicate-type` | `witness-shape` | Design 19: the witness statement has another predicateType. |
| `neg-witness-predicate-version` | `witness-shape` | Design 19: the witness statement has another witnessVersion. |
| `neg-witness-public-key-alg` | `witness-shape` | Design 10 step 2: a witness bundle whose only key has alg "x"; a malformed listed key in a witness bundle is witness-shape. |
| `neg-witness-public-keys-not-list` | `witness-shape` | Design 6.2: a witness bundle whose publicKeys is an object; a fault inside a witness bundle is witness-shape. |
| `neg-witness-shape` | `witness-shape` | Witness statement without the caller it authenticated. |
| `neg-witness-shared-tsa` | `quorum-miscount` | S4: a witness and the TSA its time comes from counted as two sources. |
| `neg-witness-signature-invalid` | `witness-shape` | Design 6.2: the witness statement's signature does not verify under the witness key; the bundle is refused as witness-shape, not given the per-signature outcome signature-invalid. |
| `neg-witness-subject-digest-not-hex` | `witness-shape` | Design 19: the witness statement has a subject sha256 that is not 64 hexadecimal digits. |
| `neg-witness-subject-digest-not-object` | `witness-shape` | Design 19: the witness statement has a subject digest that is a number; a malformed subject is witness-shape, not evidence-wrong-target. |
| `neg-witness-subject-empty` | `witness-shape` | Design 6.2: a witness statement with no subject; a fault inside a witness bundle is witness-shape. |
| `neg-witness-text-only` | `content-on-wire` | Hosted request part restriction: witness-text-only. |
| `neg-witness-time-evidence-not-list` | `witness-shape` | Design 6.2: a witness bundle whose timeEvidence is 1; a fault inside a witness bundle is witness-shape. |
| `neg-witness-two-signatures` | `witness-shape` | Design 6.2: a witness bundle's envelope carries two valid signatures; a witness envelope carries exactly one, so this is witness-shape. |
| `neg-witness-wrong-digest` | `evidence-wrong-target` | Presents the artifact digest instead of the signature digest. |
| `neg-wrong-policy-accepted` | `result-mismatch` | A token whose policy OID the verifier does not accept, counted anyway. |

## Bounded agent checker rules (I2/I3)

The illustrative card skill descriptions and local MCP tool description carry all
three fixed §11 sentences plus the §19.5 agent notice. Each description is checked
separately for all four complete strings; a notice elsewhere in the card does not
satisfy a skill description. This conservatively retains existing required language,
without adopting a discovery-description exemption or editing the normative count.

For **hosted witness requests only**, exactly one part is allowed and its sole
content variant is `data`. Deterministic first-failure precedence is:

1. Envelope/message keys, role/extension, parts-array and part allowed-key/one-of
   structure: `a2a-shape`. A part holding both data and text is malformed one-of.
2. Any structurally valid `text`, `raw` or `url` part: `content-on-wire`, including
   when appended/prepended to a valid data part or combined with a count/body fault.
3. Part count or non-object data body: `a2a-shape`.
4. Forbidden data fields (including fingerprints): `forbidden-field`.
5. Existing request-version/presented-object/kind/64-lowercase-hex-string shape:
   `a2a-shape`; digest strings must match in full, without a trailing newline.
6. Correctly shaped digest differing from the referenced DSSE signature digest:
   `evidence-wrong-target`.

These stages return before lower-priority checks. Generic A2A task/text handling is
unchanged. This does not validate every protocol metadata field or prove runtime
privacy. Current witness draft-5 checker/fixture identifiers are retained despite
§19's draft-1 prose/examples; that mismatch still needs a separate normative choice.
See the [finding dispositions](../../research/reviews/agent-registration-checker-i2-i3-dispositions.md).
No published-schema validation, client interoperability, hosted operation or SK.4
closure follows from these offline fixture checks.

## Run

```sh
python3 -I test-vectors/registration/build_fixtures.py
python3 -I test-vectors/registration/check_registration.py --verbose
python3 -I test-vectors/registration/enumerate_key_events.py      # about a minute; --quick for length <= 2
git status --short test-vectors/registration   # rebuilt files must be unchanged
# only after a change to the registration statement (needs the local openssl; contacts nothing):
python3 -I test-vectors/registration/make_real_vectors.py
# only to remake the fractional-time tokens of section 6.2 step 11 (same conditions):
python3 -I test-vectors/registration/make_real_vectors.py --fractional
```
