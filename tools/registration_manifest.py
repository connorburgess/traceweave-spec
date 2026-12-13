#!/usr/bin/env python3
"""The registration vector manifest: every file under the registration and in-toto adapter
vector directories, with its SHA-256.

Standard library only:

    python3 -I -B tools/registration_manifest.py write   # regenerate the manifest and the index digests
    python3 -I -B tools/registration_manifest.py check   # the manifest and the vector index match the files

The manifest uses the `sha256sum` / `shasum -a 256` line format (`<64 hex>  <path>`, paths
relative to the repository root, sorted), so from a checkout of a pinned commit
`shasum -a 256 -c test-vectors/registration-vectors.sha256` also checks it.

`check` also requires every row of the vector index in spec/registration-consumer.md
(`| \\`<path>\\` | \\`<sha256>\\` |`) to name a listed file with its listed digest, and fails on any
table row in that section that does not parse.
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "test-vectors" / "registration-vectors.sha256"
DIRECTORIES = ("test-vectors/registration", "test-vectors/intoto-adapter")
SKIPPED_PARTS = {"__pycache__", ".DS_Store"}
CONSUMER_PAGE = ROOT / "spec" / "registration-consumer.md"
INDEX_ROW = re.compile(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|")
LINE = re.compile(r"^([0-9a-f]{64})  (\S+)$")


def files():
    found = []
    for directory in DIRECTORIES:
        for path in (ROOT / directory).rglob("*"):
            rel = path.relative_to(ROOT)
            if path.is_file() and not SKIPPED_PARTS.intersection(rel.parts) and path.suffix != ".pyc":
                found.append(rel.as_posix())
    return sorted(found)


def digest(rel):
    h = hashlib.sha256()
    with open(ROOT / rel, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def render():
    return "".join(f"{digest(rel)}  {rel}\n" for rel in files())


def read_manifest():
    entries = {}
    for number, line in enumerate(MANIFEST.read_text(encoding="utf-8").splitlines(), 1):
        m = LINE.fullmatch(line)
        if not m or m.group(2) in entries:
            raise ValueError(f"{MANIFEST.relative_to(ROOT)} line {number}: malformed or repeated: {line!r}")
        entries[m.group(2)] = m.group(1)
    return entries


INDEX_HEADING = "## 5. Vector index"
INDEX_HEADER_ROWS = ("| Path | SHA-256 | What it shows |", "| --- | --- | --- |")


def index_rows(text):
    """The vector index of the consumer page: every table row in its section (from INDEX_HEADING to the next `## `
    heading). Returns (rows, errors); a table row that is not a header row and does not parse is an error, so no row
    is skipped silently."""
    lines = text.splitlines()
    if INDEX_HEADING not in lines:
        return [], [f"no '{INDEX_HEADING}' section"]
    rows, errors = [], []
    for line in lines[lines.index(INDEX_HEADING) + 1:]:
        if line.startswith("## "):
            break
        if not line.lstrip().startswith("|") or line in INDEX_HEADER_ROWS:
            continue
        m = INDEX_ROW.match(line)
        if m:
            rows.append((m.group(1), m.group(2)))
        else:
            errors.append(f"vector index row does not parse: {line[:100]!r}")
    return rows, errors


def check():
    failures = []
    if not MANIFEST.is_file():
        return [f"{MANIFEST.relative_to(ROOT)} is missing; run: python3 -I -B tools/registration_manifest.py write"]
    try:
        listed = read_manifest()
    except ValueError as exc:
        return [str(exc)]
    present = files()
    for rel in present:
        if rel not in listed:
            failures.append(f"not in the manifest: {rel}")
        elif listed[rel] != digest(rel):
            failures.append(f"digest differs from the manifest: {rel}")
    for rel in sorted(set(listed) - set(present)):
        failures.append(f"listed but missing: {rel}")
    if MANIFEST.read_text(encoding="utf-8") != "".join(f"{listed[r]}  {r}\n" for r in sorted(listed)):
        failures.append("the manifest is not sorted by path")
    rows, errors = index_rows(CONSUMER_PAGE.read_text(encoding="utf-8"))
    failures.extend(errors)
    if not rows:
        failures.append(f"{CONSUMER_PAGE.relative_to(ROOT)} has no vector index rows")
    for rel, sha in rows:
        if listed.get(rel) != sha:
            failures.append(f"vector index row does not match the manifest: {rel}")
    return failures


def main(argv):
    if argv == ["write"]:
        MANIFEST.write_text(render(), encoding="utf-8")
        listed = read_manifest()
        page = CONSUMER_PAGE.read_text(encoding="utf-8")
        updated = "\n".join(
            line if not (m := INDEX_ROW.match(line)) or m.group(1) not in listed
            else line.replace(m.group(2), listed[m.group(1)], 1)
            for line in page.split("\n"))
        if updated != page:
            CONSUMER_PAGE.write_text(updated, encoding="utf-8")
        print(f"wrote {MANIFEST.relative_to(ROOT)}: {len(listed)} files; vector index digests refreshed")
        return 0
    if argv == ["check"]:
        failures = check()
        for failure in failures:
            print("FAIL", failure)
        if not failures:
            print(f"registration vector manifest: {len(read_manifest())} files match; vector index matches")
        return 1 if failures else 0
    print("usage: registration_manifest.py write|check", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
