#!/usr/bin/env python3
"""Check the TypeScript/Python M3 corpus manifest proposal. Standard library only, no network.

Usage:
  python3 -I verify_manifest_ts_py.py [MANIFEST]                 exit 0 valid, 1 invalid, 2 usage or I/O error
  python3 -I verify_manifest_ts_py.py --licence-dir DIR [MANIFEST]

This is an adapter, not a second checker. It imports verify_manifest.py unchanged and runs the same schema
subset and the same semantic checks (licence, exclusions, walk recomputed from the pool snapshot, groups,
split rule and digest, totals, status) with only the language-specific values replaced:
- languages TypeScript and Python instead of Go and Rust (pool, walk and query keys, entry language, id prefix);
- manifestVersion traceweave-m3-corpus-manifest-ts-py-draft-1 and protocolVersion m3-eval-draft-10;
- selection.eligiblePathRules, a record of the proposed path rules (one string per language);
- dependencyEdges.declaredIn: package.json, pyproject.toml, setup.cfg, setup.py or requirements.txt;
- the topics ignored when labelling same-domain searches.
The development-exposed owners microsoft and python are checked as required exclusions in addition to the
Go/Rust ones. The self-test of verify_manifest.py is Go/Rust-specific and is not offered here.
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_manifest as vm  # noqa: E402

LANGUAGES = ("TypeScript", "Python")
EXTRA_EXCLUDED_OWNERS = {"microsoft": "development-exposed", "python": "development-exposed"}


def adapted_schema(base):
    s = copy.deepcopy(base)
    p = s["properties"]
    p["manifestVersion"]["const"] = "traceweave-m3-corpus-manifest-ts-py-draft-1"
    p["protocolVersion"]["const"] = "m3-eval-draft-10"
    sel = p["selection"]
    sel["required"].append("eligiblePathRules")
    sel["properties"]["eligiblePathRules"] = {
        "type": "object", "additionalProperties": False, "required": list(LANGUAGES),
        "properties": {lang: {"type": "string", "minLength": 20} for lang in LANGUAGES}}
    sel["properties"]["queries"] = {
        "type": "object", "additionalProperties": False, "required": list(LANGUAGES),
        "properties": {lang: {"type": "string", "pattern": f"^language:{lang} "} for lang in LANGUAGES}}
    for key, ref in (("pools", "#/$defs/pool"), ("walks", "#/$defs/walk")):
        p[key]["required"] = list(LANGUAGES)
        p[key]["properties"] = {lang: {"$ref": ref} for lang in LANGUAGES}
    p["dependencyEdges"]["items"]["properties"]["declaredIn"]["enum"] = [
        "package.json", "pyproject.toml", "setup.cfg", "setup.py", "requirements.txt"]
    s["$defs"]["language"]["enum"] = list(LANGUAGES)
    s["$defs"]["entry"]["properties"]["id"]["pattern"] = "^(typescript|python)-[a-z0-9.-]+$"
    return s


def main(argv):
    args = list(argv)
    licence_dir = None
    if "--licence-dir" in args:
        i = args.index("--licence-dir")
        if i + 1 >= len(args):
            print("usage: verify_manifest_ts_py.py [--licence-dir DIR] [MANIFEST]", file=sys.stderr)
            return 2
        licence_dir = args[i + 1]
        del args[i:i + 2]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: verify_manifest_ts_py.py [--licence-dir DIR] [MANIFEST]", file=sys.stderr)
        return 2
    manifest_path = Path(args[0]) if args else HERE / "manifest-proposal-ts-py.json"

    def strict(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            raise vm.Invalid("E-JSON", "duplicate key")
        return dict(pairs)
    try:
        schema = adapted_schema(json.loads((HERE / "manifest.schema.json").read_text(encoding="utf-8")))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"), object_pairs_hook=strict)
    except OSError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    except (ValueError, vm.Invalid) as err:
        print(f"INVALID E-JSON: {err}")
        return 1

    vm.LANGUAGES = LANGUAGES
    vm.IGNORED_TOPICS = {"typescript", "javascript", "python", "python3", "hacktoberfest"}
    vm.REQUIRED_EXCLUDED_OWNERS = {**vm.REQUIRED_EXCLUDED_OWNERS, **EXTRA_EXCLUDED_OWNERS}
    try:
        info = vm.verify(manifest, schema)
        checked = vm.recheck_licences(manifest, licence_dir) if licence_dir else None
    except vm.Invalid as err:
        print(f"INVALID {err}")
        return 1
    if checked is not None:
        print(f"licence recheck: {checked} licence files match SHA-256, length and classification")
    print(f"VALID: {info['entries']} entries; split digest {info['digest']}; "
          f"{info['negativeSearches']} held-out negative searches; {info['sameDomainSearches']} labelled same-domain")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
