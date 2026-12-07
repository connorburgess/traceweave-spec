#!/usr/bin/env python3
"""Check the TypeScript/Python M3 corpus manifest proposal. Standard library only, no network.

Usage:
  python3 -I verify_manifest_ts_py.py [MANIFEST]                 exit 0 valid, 1 invalid, 2 usage or I/O error
  python3 -I verify_manifest_ts_py.py --licence-dir DIR [MANIFEST]
  python3 -I verify_manifest_ts_py.py --self-test [MANIFEST]     exit 0 when the manifest passes and every
                                                                 generated broken copy is rejected with its
                                                                 expected error code

This is an adapter, not a second checker. It imports verify_manifest.py unchanged and runs the same schema
subset and the same semantic checks (licence, exclusions, walk recomputed from the pool snapshot, groups,
split rule and digest, totals, status) with only the language-specific values replaced:
- languages TypeScript and Python instead of Go and Rust (pool, walk and query keys, entry language, id prefix);
- manifestVersion traceweave-m3-corpus-manifest-ts-py-draft-1, protocolVersion m3-eval-tspy-draft-4 and protocol
  research/drafts/evaluation-protocol-ts-py.md (the TypeScript/Python revision of M3, decision D1);
- selection.eligiblePathRules, the proposed path rules, pinned to the exact text in PATH_RULES below;
- dependencyEdges.declaredIn: the file name package.json, pyproject.toml, setup.cfg or requirements*.txt (the files the
  proposed dependency rule reads; setup.py is not read);
- the topics ignored when labelling same-domain searches.
The development-exposed owners microsoft and python are checked as required exclusions in addition to the
Go/Rust ones. One check is added (E-QUERY): each query string must equal the one derived from queryBounds, and
the bounds must be three years (created) and one year (pushed) before snapshotDate. --self-test uses its own
TypeScript/Python mutations; the Go/Rust self-test of verify_manifest.py is not run on this manifest.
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
PATH_RULES = {
    "TypeScript": "ends in .ts, .mts or .cts; not .d.ts, .d.mts, .d.cts or *.d.*.ts; not *.test.ts or *.spec.ts "
                  "(also .mts, .cts); file name does not start with '.'; no directory component is node_modules, "
                  "vendor, testdata, third_party, third-party, examples, example, test, tests, __tests__, __mocks__, "
                  "fixtures, dist or build, or starts with '.'",
    "Python": "ends in .py or .pyw; file name is not setup.py or conftest.py, does not start with test_ or '.', and "
              "does not end in _test.py, _pb2.py or _pb2_grpc.py; no directory component is vendor, vendored, "
              "_vendor, testdata, third_party, third-party, examples, example, test, tests, node_modules, "
              "site-packages, __pycache__, venv, build or dist, or starts with '.'",
}


def adapted_schema(base):
    s = copy.deepcopy(base)
    p = s["properties"]
    p["manifestVersion"]["const"] = "traceweave-m3-corpus-manifest-ts-py-draft-1"
    p["protocolVersion"]["const"] = "m3-eval-tspy-draft-4"
    p["protocol"]["const"] = "research/drafts/evaluation-protocol-ts-py.md"
    sel = p["selection"]
    sel["required"].append("eligiblePathRules")
    sel["properties"]["eligiblePathRules"] = {
        "type": "object", "additionalProperties": False, "required": list(LANGUAGES),
        "properties": {lang: {"const": PATH_RULES[lang]} for lang in LANGUAGES}}
    sel["properties"]["queries"] = {
        "type": "object", "additionalProperties": False, "required": list(LANGUAGES),
        "properties": {lang: {"type": "string", "pattern": f"^language:{lang} "} for lang in LANGUAGES}}
    for key, ref in (("pools", "#/$defs/pool"), ("walks", "#/$defs/walk")):
        p[key]["required"] = list(LANGUAGES)
        p[key]["properties"] = {lang: {"$ref": ref} for lang in LANGUAGES}
    p["dependencyEdges"]["items"]["properties"]["declaredIn"] = {
        "type": "string", "pattern": r"^(package\.json|pyproject\.toml|setup\.cfg|requirements[^/]*\.txt)$"}
    s["$defs"]["language"]["enum"] = list(LANGUAGES)
    s["$defs"]["entry"]["properties"]["id"]["pattern"] = "^(typescript|python)-[a-z0-9.-]+$"
    return s


def check_queries(m):
    sel, b = m["selection"], m["selection"]["queryBounds"]
    for lang in LANGUAGES:
        want = (f"language:{lang} stars:>={b['minStars']} fork:false archived:false size:<={b['maxSizeKiB']} "
                f"created:<{b['createdBefore'][:10]} pushed:>={b['pushedSince'][:10]}")
        if sel["queries"][lang] != want:
            raise vm.Invalid("E-QUERY", f"{lang} query {sel['queries'][lang]!r} should be {want!r}")
    y, md = int(m["snapshotDate"][:4]), m["snapshotDate"][4:]
    if b["createdBefore"] != f"{y - 3}{md}T00:00:00Z" or b["pushedSince"] != f"{y - 1}{md}T00:00:00Z":
        raise vm.Invalid("E-QUERY", "createdBefore and pushedSince must be 3 and 1 years before snapshotDate")


def patch_module():
    vm.LANGUAGES = LANGUAGES
    vm.IGNORED_TOPICS = {"typescript", "javascript", "python", "python3", "hacktoberfest"}
    vm.REQUIRED_EXCLUDED_OWNERS = {**vm.REQUIRED_EXCLUDED_OWNERS, **EXTRA_EXCLUDED_OWNERS}


def verify(m, schema):
    patch_module()
    info = vm.verify(m, schema)
    check_queries(m)
    return info


def mutations(m):
    """Yield (name, expected code, broken copy); each breaks one rule on the TypeScript/Python keys."""
    def mut(name, code, fn):
        b = copy.deepcopy(m)
        fn(b)
        return name, code, b

    def entry(b, lang="Python", split=None):
        return next(e for e in b["entries"] if e["language"] == lang and (split is None or e["split"] == split))

    def first_rejected(b, lang):
        return next(w for w in b["walks"][lang] if w["verdict"] == "rejected" and "facts" in w)

    def accept_rejected(b):
        w = first_rejected(b, "TypeScript")
        w["verdict"] = "accepted"
        w.pop("reason")

    def edge(b):
        x, y = entry(b, "TypeScript", "held-out"), entry(b, "TypeScript", "tuning")
        b["dependencyEdges"].append({"from": x["fullName"], "to": y["fullName"], "declaredIn": "package.json"})

    def swap_walk(b):
        w = b["walks"]["Python"]
        w[0], w[1] = w[1], w[0]

    def flip(b):
        e = entry(b)
        e["split"] = "tuning" if e["split"] == "held-out" else "held-out"

    def rename_group(b):
        entry(b, "TypeScript")["splitGroup"] = "someone-else"

    yield mut("microsoft exclusion dropped", "E-EXCLUSION-LIST", lambda b: b["exclusions"]["excludedOwners"].pop("microsoft"))
    yield mut("python exclusion dropped", "E-EXCLUSION-LIST", lambda b: b["exclusions"]["excludedOwners"].pop("python"))
    yield mut("golang exclusion dropped", "E-EXCLUSION-LIST", lambda b: b["exclusions"]["excludedOwners"].pop("golang"))
    yield mut("M3 protocol version", "E-SCHEMA", lambda b: b.update(protocolVersion="m3-eval-draft-10"))
    yield mut("older TS/PY protocol version", "E-SCHEMA", lambda b: b.update(protocolVersion="m3-eval-tspy-draft-3"))
    yield mut("M3 protocol file", "E-SCHEMA", lambda b: b.update(protocol="research/drafts/evaluation-protocol.md"))
    yield mut("path rules removed", "E-SCHEMA", lambda b: b["selection"].pop("eligiblePathRules"))
    yield mut("path rule text changed", "E-SCHEMA",
              lambda b: b["selection"]["eligiblePathRules"].update(TypeScript=PATH_RULES["TypeScript"] + "; also .tsx"))
    yield mut("query relabelled Go", "E-SCHEMA",
              lambda b: b["selection"]["queries"].update(Python=b["selection"]["queries"]["Python"].replace("Python", "Go", 1)))
    yield mut("query differs from bounds", "E-QUERY",
              lambda b: b["selection"]["queries"].update(TypeScript=b["selection"]["queries"]["TypeScript"].replace("2000", "1000")))
    yield mut("bounds not relative to snapshot", "E-QUERY", lambda b: b.update(snapshotDate="2026-12-07"))
    yield mut("Go pool key", "E-SCHEMA", lambda b: b["pools"].update(Go=b["pools"].pop("Python")))
    yield mut("declaredIn go.mod", "E-SCHEMA",
              lambda b: b["dependencyEdges"].append({"from": "a/b", "to": "c/d", "declaredIn": "go.mod"}))
    yield mut("declaredIn setup.py", "E-SCHEMA",
              lambda b: b["dependencyEdges"].append({"from": "a/b", "to": "c/d", "declaredIn": "setup.py"}))
    yield mut("entry language Go", "E-SCHEMA", lambda b: entry(b).update(language="Go"))
    yield mut("two accepted entries dependency-linked", "E-DEPENDENCY-LINKED", edge)
    yield mut("rejected verdict turned into acceptance", "E-WALK", accept_rejected)
    yield mut("walk positions swapped", "E-WALK", swap_walk)
    yield mut("split flipped", "E-SPLIT-RULE", flip)
    yield mut("revision changed", "E-URL", lambda b: entry(b, "TypeScript").update(revision="0" * 40))
    yield mut("licence not allowed", "E-LICENCE", lambda b: entry(b)["licence"]["files"][0].update(spdx="GPL-3.0"))
    yield mut("group renamed", "E-GROUP", rename_group)
    yield mut("entry topics differ from pool", "E-POOL", lambda b: entry(b).update(topics=["x"]))
    yield mut("totals changed", "E-TOTALS", lambda b: b["totals"]["all"].update(repositories=0))
    yield mut("entry acquired in a proposed manifest", "E-STATUS", lambda b: entry(b).update(status="acquired"))


def self_test(m, schema):
    verify(m, schema)
    rejected, failures = 0, []
    for name, code, b in mutations(m):
        try:
            verify(b, schema)
            failures.append(f"{name}: accepted, expected {code}")
        except vm.Invalid as err:
            if err.code == code:
                rejected += 1
            else:
                failures.append(f"{name}: {err.code}, expected {code}")
    return rejected, failures


def main(argv):
    args = list(argv)
    selftest = "--self-test" in args
    if selftest:
        args.remove("--self-test")
    licence_dir = None
    if "--licence-dir" in args:
        i = args.index("--licence-dir")
        if i + 1 >= len(args):
            print("usage: verify_manifest_ts_py.py [--self-test] [--licence-dir DIR] [MANIFEST]", file=sys.stderr)
            return 2
        licence_dir = args[i + 1]
        del args[i:i + 2]
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: verify_manifest_ts_py.py [--self-test] [--licence-dir DIR] [MANIFEST]", file=sys.stderr)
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

    if selftest:
        try:
            rejected, failures = self_test(manifest, schema)
        except vm.Invalid as err:
            print(f"INVALID {err}")
            return 1
        for f in failures:
            print("FAIL", f)
        print(f"self-test: manifest valid; {rejected} broken copies rejected with the expected code; {len(failures)} failures")
        return 0 if not failures else 1
    try:
        info = verify(manifest, schema)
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
