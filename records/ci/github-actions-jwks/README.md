# GitHub Actions OIDC key archive

A public, dated record of the key sets (JWKS) that GitHub publishes for its Actions OIDC issuer, `https://token.actions.githubusercontent.com`. GitHub's JWKS lists current keys only, so a CI binding (see [the CI signing design](../../../research/drafts/ci-signing-design.md), §2.4) whose token was signed with a since-retired key can still be checked offline against a key recorded here while it was current.

**This archive is evidence, not a trust anchor.** It records what GitHub's endpoint returned and when it was fetched. It adds no trust beyond GitHub's own key publication, and a verifier decides for themselves whether to rely on it, compare it with their own snapshots, or ignore it.

## Layout

- `sets/<first-seen UTC date>-<sha256>.json`: one file per distinct key set. `<sha256>` is the SHA-256 of the file's exact bytes. The content is the JWKS as published (every member of every key, including `x5c` and `x5t`), in canonical form: keys ordered by `kid`, object members sorted, two-space indentation, a final newline. Reordering by GitHub is therefore not a new set; any change to a member is.
- `index.json`: derived from the set files.
  - `sets`: each set's file, SHA-256, `kids`, and `firstSeen` / `lastSeen` (UTC, `YYYY-MM-DDTHH:MM:SSZ`).
  - `keys`: one entry per `kid`, with `kty`, `n` and `e` as published, `keySha256` (SHA-256 of the DER SubjectPublicKeyInfo built from `n` and `e`), `modulusBits`, `observedFrom` / `observedTo` (earliest first-seen and latest last-seen over the sets holding the key) and the SHA-256s of those sets. The members `kid`, `kty`, `n`, `e`, `keySha256`, `observedFrom` and `observedTo` are the `jwks` entry of a `ciIdentities` policy (design §2.4), so a verifier can copy them.

Every key is RSA, `RS256` / `sig` where stated, with a modulus of at least 2048 bits and no private members. A `kid` that ever names two different keys fails the check.

## How it is kept

[`tools/jwks_archive.py`](../../../tools/jwks_archive.py), standard library only:

- `update` fetches the issuer's discovery document, follows its `jwks_uri` (only under the issuer's own origin, no redirects), and writes a new set file only when the canonical set differs from every archived one. When the set is already archived, it moves that set's `lastSeen` forward only if the recorded time is at least seven days old, so the daily job commits at most weekly when nothing changes. The same archive, key set and time give byte-identical output, and a second run changes nothing.
- `check` verifies the archive: file names, digests, canonical form, key validity, `kid` uniqueness, and that `index.json` is exactly what the sets imply. `tools/validate.py` runs it.

The [scheduled workflow](../../../.github/workflows/jwks-archive.yml) runs `update` daily and commits any change to `main` as `github-actions[bot]`, after running `check`. If the push is refused, it rebases onto the current `main` once and tries again; if that fails too, the commit is left on a branch named `jwks-archive/<date>-<run id>` and the run fails. GitHub starts no other workflow for a push made with the job's own token, so these commits get no `validate` run and no signing run of their own; the next push or pull request that contains them is validated in full. The workflow first committed to `roadmap-v2`; its updates of 2026-12-14 and 2026-12-22 were copied to `main` by pull request #135.

## Precision

- `firstSeen` is when this archive first fetched the set, which can be after GitHub started using it. `lastSeen` can lag the last fetch by up to seven days, so `observedTo` is a lower bound on when a key was last published, and a key's removal is dated to within about a week. A set that returns after another set replaced it keeps its first file; its `firstSeen`–`lastSeen` span then covers the gap.
- Gaps in the scheduled job (outages, disabled workflows) are not recorded; the times are bounds, not a continuous log.
