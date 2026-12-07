#!/usr/bin/env python3
"""Recompute the selection-rules digest of the TS/PY evaluation protocol.

The digest is defined in the header of research/drafts/evaluation-protocol-ts-py.md:
the SHA-256 of the file's bytes from the first byte of the first line whose entire
content (before its LF) is exactly "## 3. Corpus", up to, not including, the first
byte of the first line whose entire content is exactly "## 5. Tuning".

Usage (from the repository root, standard library only):
  python3 tools/tspy_selection_digest.py            print the digest
  python3 tools/tspy_selection_digest.py --check    also compare it with the header; exit 1 if they differ

Equivalent one-liner:
  awk '$0=="## 3. Corpus"{p=1} $0=="## 5. Tuning"{exit} p' research/drafts/evaluation-protocol-ts-py.md | shasum -a 256
"""

from __future__ import annotations

import hashlib
from pathlib import Path
import re
import sys

PROTOCOL = Path(__file__).resolve().parents[1] / "research/drafts/evaluation-protocol-ts-py.md"
START = b"## 3. Corpus"
END = b"## 5. Tuning"


def selection_range(data: bytes) -> bytes:
    lines = data.split(b"\n")
    offsets, pos = [], 0
    for line in lines:
        offsets.append(pos)
        pos += len(line) + 1
    starts = [i for i, line in enumerate(lines) if line == START]
    if not starts:
        raise SystemExit(f"no line equal to {START.decode()!r}")
    ends = [i for i, line in enumerate(lines) if line == END and i > starts[0]]
    if not ends:
        raise SystemExit(f"no line equal to {END.decode()!r} after {START.decode()!r}")
    return data[offsets[starts[0]]:offsets[ends[0]]]


def main(argv: list[str]) -> int:
    data = PROTOCOL.read_bytes()
    digest = hashlib.sha256(selection_range(data)).hexdigest()
    print(digest)
    if "--check" in argv:
        m = re.search(rb"\*\*Selection-rules digest\*\* \(SHA-256\): `([0-9a-f]{64})`", data)
        recorded = m.group(1).decode() if m else None
        if recorded != digest:
            print(f"header records {recorded}, computed {digest}", file=sys.stderr)
            return 1
        print("matches the header")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
