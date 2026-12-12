"""Shared pieces of the spec repository's keyless CI signer: the CI binding object, the OIDC
audience that names one signature, event rules, the git tree manifest and the release manifest.

Copied from the implementation repository's prototype (connorburgess/traceweave, commit
807809171d39543188400134aeae53ecde6b01cc, tools/ci-signing-action/ci_binding.py) for the CI.4
trial on this repository. Changes from that copy: the strict manifest readers
(parse_tree_manifest, parse_release_manifest and their helpers) are removed, because only the
prototype's verifier used them; this repository's verifier is the CI.1 checker
(test-vectors/ci-signing/check_ci_signing.py). Nothing else changed.

Standard library only. sign.py imports this file by path. Formats follow the CI signing design
draft (binding traceweave-ci-binding-draft-1, manifest traceweave-git-tree-manifest-v1); every
identifier here is a proposal, not frozen.
"""
import base64
import hashlib
import json
import subprocess

BINDING_VERSION = "traceweave-ci-binding-draft-1"
BINDING_FIELDS = frozenset({
    "bindingVersion", "bundleSha256", "statementSha256", "signatureIndex", "keySha256",
    "provider", "token",
})
PROVIDER = "github-actions"
AUDIENCE_PREFIX = "traceweave-ci-v1:"
GITHUB_ISSUER = "https://token.actions.githubusercontent.com"
MANIFEST_VERSION = "traceweave-git-tree-manifest-v1"
RELEASE_MANIFEST_VERSION = "traceweave-release-manifest-v1"
RELEASE_MANIFEST_SUBJECT = "release-manifest"
MANIFEST_SUBJECT = "git-tree-manifest"
MANIFEST_CONTENT_KIND = "git-tree-manifest"
ARTIFACT_CONTENT_KIND = "release-artifact"
DEFAULT_EVENTS = ("push", "release")

# Events that run in the base repository's context on code it has not accepted (fork pull
# requests, pull_request_target, workflow_run, comment triggers). Refused by the signer and
# the verifier whatever an allow-list or policy says.
_FORBIDDEN_EVENTS = frozenset({
    "pull_request", "pull_request_target", "workflow_run", "issue_comment",
})


class JsonError(ValueError):
    def __init__(self, code, detail):
        super().__init__(detail)
        self.code = code


def forbidden_event(event_name):
    return (not isinstance(event_name, str) or event_name in _FORBIDDEN_EVENTS
            or event_name.startswith("pull_request"))


def is_pull_ref(ref):
    return isinstance(ref, str) and ref.startswith("refs/pull/")


def audience_for_signature(sig_bytes):
    """aud = "traceweave-ci-v1:" + hex(SHA-256(raw signature bytes)): the token then vouches
    for one signature over one statement, not for everything a key might sign."""
    return AUDIENCE_PREFIX + hashlib.sha256(sig_bytes).hexdigest()


def strict_loads(data):
    """JSON with duplicate keys and non-finite numbers refused."""
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise JsonError("duplicate-key", f"repeated key {k!r}")
            out[k] = v
        return out

    def bad_constant(c):
        raise JsonError("not-strict-json", f"constant {c}")

    if isinstance(data, bytes):
        data = data.decode("utf-8")
    return json.loads(data, object_pairs_hook=pairs, parse_constant=bad_constant)


def dumps(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def b64url_decode(s, allow_empty=False):
    """Unpadded, canonical base64url only: no '=', no stray low bits in the last character."""
    if not isinstance(s, str) or (not s and not allow_empty) or len(s) % 4 == 1 \
            or any(c not in _B64URL for c in s):
        raise ValueError("not unpadded base64url")
    raw = base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    if b64url_encode(raw) != s:
        raise ValueError("not canonical base64url")
    return raw


def b64url_encode(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


_B64URL = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_")


# ---- the bundle side of the binding ---------------------------------------------------

def bundle_parts(bundle_bytes):
    """(statement bytes, [(raw signature bytes, keyid)], {keySha256: (keyid, public key hex)})."""
    bundle = strict_loads(bundle_bytes)
    env = bundle["envelope"]
    statement = base64.b64decode(env["payload"], validate=True)
    sigs = [(base64.b64decode(s["sig"], validate=True), s["keyid"]) for s in env["signatures"]]
    keys = {}
    for k in bundle["verificationMaterial"]["publicKeys"]:
        keys[hashlib.sha256(bytes.fromhex(k["publicKeyHex"])).hexdigest()] = (k["keyid"], k["publicKeyHex"])
    return statement, sigs, keys


def make_binding(bundle_bytes, token, signature_index=0):
    statement, sigs, keys = bundle_parts(bundle_bytes)
    keyid = sigs[signature_index][1]
    key_sha = [ks for ks, (kid, _) in keys.items() if kid == keyid]
    if len(key_sha) != 1:
        raise ValueError("the signature's keyid does not name exactly one public key")
    return {
        "bindingVersion": BINDING_VERSION,
        "bundleSha256": hashlib.sha256(bundle_bytes).hexdigest(),
        "statementSha256": hashlib.sha256(statement).hexdigest(),
        "signatureIndex": signature_index,
        "keySha256": key_sha[0],
        "provider": PROVIDER,
        "token": token,
    }


# ---- subject names --------------------------------------------------------------------

def artifact_label(name):
    """Deterministic draft-5 subject name for an asset name: lower-cased, characters
    outside [a-z0-9._-] become '-', at most 64 characters, first character [a-z0-9]."""
    label = "".join(c if c in _LABEL_CHARS else "-" for c in name.lower())[:64]
    if not label or label[0] not in _LABEL_FIRST:
        raise ValueError(f"asset name {name!r} gives no valid subject name")
    return label


_LABEL_FIRST = frozenset("abcdefghijklmnopqrstuvwxyz0123456789")
_LABEL_CHARS = _LABEL_FIRST | frozenset("._-")


# ---- git tree manifest (draft §1.2) ---------------------------------------------------

def git_tree_manifest(repo_dir, commit, filters=()):
    """traceweave-git-tree-manifest-v1 bytes for `commit`, read only from git's object
    store (never the working tree):

        traceweave-git-tree-manifest-v1\\n object-format <f>\\n commit <id>\\n tree <id>\\n
        paths all\\n \\n
        then, sorted by raw path bytes, one record per entry, NUL-terminated:
        <mode> <sha256 of blob bytes> <length> <path>      (100644, 100755, 120000)
        160000 gitlink:<id> - <path>                       (submodule)

    Symlinks hash the link-target blob; blobs are hashed as stored (no filters, no LFS).
    With `filters` (raw-byte entries; one ending in '/' selects a directory, any other one
    path), the header says `paths filtered` and lists each as `filter <entry>`, and only
    selected records are kept."""
    filters = [f if isinstance(f, bytes) else f.encode() for f in filters]
    if filters != sorted(set(filters)) or any(not f or f.startswith(b"/") or b"\0" in f or b"\n" in f
                                              for f in filters):
        raise ValueError("filter entries are non-empty, relative, unique and sorted by raw bytes")
    def git(*args):
        return subprocess.run(["git", "-C", repo_dir, *args], check=True, capture_output=True).stdout

    fmt = git("rev-parse", "--show-object-format").decode().strip()
    full = git("rev-parse", "--verify", "--end-of-options", f"{commit}^{{commit}}").decode().strip()
    if full != commit:
        raise ValueError(f"{commit} is not a full commit id in this repository")
    tree = git("rev-parse", f"{commit}^{{tree}}").decode().strip()

    entries = []
    for raw in git("ls-tree", "-r", "-z", "--full-tree", commit).split(b"\0"):
        if raw:
            meta, path = raw.split(b"\t", 1)
            mode, kind, oid = meta.decode().split(" ")
            entries.append((path, mode, kind, oid))
    if filters:
        entries = [e for e in entries
                   if any(e[0] == f or (f.endswith(b"/") and e[0].startswith(f)) for f in filters)]
    entries.sort(key=lambda e: e[0])

    blobs = sorted({oid for _, mode, kind, oid in entries if kind == "blob"})
    digests = _blob_digests(repo_dir, blobs)
    paths = (b"paths filtered\n" + b"".join(b"filter " + f + b"\n" for f in filters)) if filters else b"paths all\n"
    out = [f"{MANIFEST_VERSION}\nobject-format {fmt}\ncommit {commit}\ntree {tree}\n".encode() + paths + b"\n"]
    for path, mode, kind, oid in entries:
        if mode == "160000" and kind == "commit":
            out.append(b"160000 gitlink:%s - %s\0" % (oid.encode(), path))
        elif kind == "blob" and mode in ("100644", "100755", "120000"):
            sha, length = digests[oid]
            out.append(b"%s %s %d %s\0" % (mode.encode(), sha.encode(), length, path))
        else:
            raise ValueError(f"unexpected tree entry {mode} {kind} for {path!r}")
    return b"".join(out)


def _blob_digests(repo_dir, oids):
    """SHA-256 and length of each blob, streamed through one `git cat-file --batch`."""
    result = {}
    if not oids:
        return result
    p = subprocess.Popen(["git", "-C", repo_dir, "cat-file", "--batch"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        for oid in oids:
            p.stdin.write(oid.encode() + b"\n")
            p.stdin.flush()
            header = p.stdout.readline().split()
            if len(header) != 3 or header[1] != b"blob" or header[0].decode() != oid:
                raise ValueError(f"cat-file did not return blob {oid}")
            remaining = size = int(header[2])
            h = hashlib.sha256()
            while remaining:
                chunk = p.stdout.read(min(remaining, 1 << 20))
                if not chunk:
                    raise ValueError("cat-file output ended early")
                h.update(chunk)
                remaining -= len(chunk)
            if p.stdout.read(1) != b"\n":
                raise ValueError("cat-file output is malformed")
            result[oid] = (h.hexdigest(), size)
    finally:
        p.stdin.close()
        p.stdout.close()
        p.wait()
    return result


def release_manifest(tag, commit, assets):
    """traceweave-release-manifest-v1 bytes. `assets`: [(asset name, label, bytes digest
    hex, length)]. Records are sorted by subject label; colliding labels are refused."""
    records = {}
    for asset, label, sha, length in assets:
        name = artifact_label(asset)
        if name in records or name in (MANIFEST_SUBJECT, RELEASE_MANIFEST_SUBJECT):
            raise ValueError(f"subject name collision: {name}")
        if "\0" in asset or "\0" in label:
            raise ValueError("asset name or label holds NUL")
        records[name] = (sha, length, asset, label)
    if not tag or "\n" in tag:
        raise ValueError("tag")
    out = [f"{RELEASE_MANIFEST_VERSION}\ntag {tag}\ncommit {commit}\n\n".encode()]
    for name in sorted(records):
        sha, length, asset, label = records[name]
        out.append(f"{name} {sha} {length}\0{asset}\0{label}\0".encode())
    return b"".join(out)
