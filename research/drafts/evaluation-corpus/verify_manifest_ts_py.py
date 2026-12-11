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
- manifestVersion traceweave-m3-corpus-manifest-ts-py-draft-2, protocolVersion m3-eval-tspy-draft-6 and protocol
  research/drafts/evaluation-protocol-ts-py.md (the TypeScript/Python revision of M3, decision D1);
- selectionRulesVersion 3 and selectionRulesDigest, the protocol's selection-rules digest (protocol header). Version 3
  changes only the exclusion bound of protocol section 3.3, which this checker does not see; its path rules, walk
  and links are version 2's;
- selection.eligiblePathRules, the path rules of protocol section 3.2 (selection rules version 2), pinned to the
  exact text in PATH_RULES below;
- dependencyEdges.declaredIn: the file name package.json, pyproject.toml, setup.cfg or requirements*.txt (the files the
  dependency rule reads; setup.py is not read);
- the topics ignored when labelling same-domain searches.
The development-exposed owners microsoft and python are checked as required exclusions in addition to the
Go/Rust ones. Checks added (harness change 6 of the protocol):
- E-QUERY: each query string must equal the one derived from queryBounds, and the bounds must be three years
  (created) and one year (pushed) before snapshotDate;
- E-SELECTION-DIGEST: selectionRulesDigest must equal the SHA-256 of the protocol file's bytes from the line
  "## 3. Corpus" up to the line "## 5. Tuning" (the protocol header's definition), read from PROTOCOL;
- E-PATH-RULES: every walk record with path counts carries pathRuleExclusions, the per-repository count of paths
  removed by each path rule of section 3.2 that the language has: empty-file for both languages (decision D4),
  and minified-name and compiled-sibling for TypeScript only;
- E-PATH-COUNTS: the walk facts (eligiblePathCount, eligiblePathBytes, oversizePathCount and pathRuleExclusions)
  equal the committed version-2 recount from the pinned tree listings: for TypeScript, ts-v2-path-counts.json for
  walk 1 to 35 and ts-v2-walk-36-40.json for the positions after 35, whose revision, resolution time, licence
  files, submoduleCount and symlinkCount must also equal that file (E-PINNED-FACTS); for Python,
  py-v2-path-counts.json, which holds the per-repository count of 0-byte paths (decision D4);
- E-LINKS: protocol section 4.1 rule 1 (version 2) is recomputed in walk order from the committed package.json
  facts (ts-v2-dependency-facts.json for walk 1 to 35, ts-v2-walk-36-40.json after it): the names of a repository
  are the name values of its counted package.json files, except one below the repository root whose private field
  is true (the private-package exception); a position is linked to an earlier accepted one when a dependency key
  of one equals a name of the other. A dependency-linked position must first pass the walk rules (licence, path
  minimum, byte limit) on its own facts, which verify_manifest.check skips for link reasons. The manifest's dependency-linked rejections, their linkedTo (the earliest
  linked accepted position) and dependencyEdges (one per rejection, from the declaring repository to the
  declared one, declaredIn package.json) must equal the recomputation. TypeScript links are read before
  acquisition from the pinned package.json files (protocol section 4.3, version 2), so a proposed manifest may
  carry them; every other acquisition-time rejection, and any Python one, still needs an acquired manifest
  (E-STATUS), and so does any eligibleFileCountAfterContentRules fact. Acquisition recomputes the links from the
  fetched package.json bytes and stops on any difference (coordinator ruling Q3, 2026-12-11).
--self-test uses its own TypeScript/Python mutations; the Go/Rust self-test of verify_manifest.py is not run on
this manifest.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_manifest as vm  # noqa: E402

LANGUAGES = ("TypeScript", "Python")
EXTRA_EXCLUDED_OWNERS = {"microsoft": "development-exposed", "python": "development-exposed"}
PROTOCOL = HERE.parent / "evaluation-protocol-ts-py.md"
SELECTION_RULES_DIGEST = "7f3ae31481f37c57a3815e48e475302f30618e760c0342d2c74c3b37ab8442ce"
PATH_RULES = {
    "TypeScript": "ends in .ts, .mts, .cts, .tsx, .js, .mjs, .cjs or .jsx; not .d.ts, .d.mts, .d.cts or *.d.*.ts; "
                  "not .min.js, .min.mjs, .min.cjs or .min.jsx (minified-name); no extension preceded by .test or "
                  ".spec; file name does not start with '.'; no directory component is node_modules, vendor, "
                  "testdata, third_party, third-party, examples, example, test, tests, __tests__, __mocks__, "
                  "fixtures, dist or build, or starts with '.'; not a .js, .mjs, .cjs or .jsx path with stem s when "
                  "the tree has s.ts, s.mts, s.cts, s.tsx, s.d.ts, s.d.mts or s.d.cts (compiled-sibling); not 0 bytes "
                  "(empty-file)",
    "Python": "ends in .py or .pyw; file name is not setup.py or conftest.py, does not start with test_ or '.', and "
              "does not end in _test.py, _pb2.py or _pb2_grpc.py; no directory component is vendor, vendored, "
              "_vendor, testdata, third_party, third-party, examples, example, test, tests, node_modules, "
              "site-packages, __pycache__, venv, build or dist, or starts with '.'; not 0 bytes (empty-file)",
}
# Path rules counted per repository (protocol 3.2): those each language has, and the M3 3.4 rules that may occur.
PATH_RULE_KEYS = {"TypeScript": {"compiled-sibling", "empty-file", "minified-name"}, "Python": {"empty-file"}}
OPTIONAL_RULE_KEYS = {"path-unsafe", "path-case-collision"}
FACT_FILES = {"counts": "ts-v2-path-counts.json", "dependencies": "ts-v2-dependency-facts.json",
              "pinned": "ts-v2-walk-36-40.json", "pycounts": "py-v2-path-counts.json"}


def adapted_schema(base):
    s = copy.deepcopy(base)
    p = s["properties"]
    p["manifestVersion"]["const"] = "traceweave-m3-corpus-manifest-ts-py-draft-2"
    p["protocolVersion"]["const"] = "m3-eval-tspy-draft-6"
    p["protocol"]["const"] = "research/drafts/evaluation-protocol-ts-py.md"
    p["selectionRulesVersion"] = {"const": 3}
    p["selectionRulesDigest"] = {"const": SELECTION_RULES_DIGEST}
    s["required"] += ["selectionRulesVersion", "selectionRulesDigest"]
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
    rule_names = sorted(set().union(*PATH_RULE_KEYS.values()) | OPTIONAL_RULE_KEYS)
    s["$defs"]["walk"]["items"]["properties"]["facts"]["properties"]["pathRuleExclusions"] = {
        "type": "object", "additionalProperties": False,
        "properties": {k: {"type": "integer", "minimum": 0} for k in rule_names}}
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


def selection_digest(protocol_bytes):
    """Protocol header: bytes from the first line that is exactly '## 3. Corpus' up to the first that is '## 5. Tuning'."""
    lines = protocol_bytes.split(b"\n")
    try:
        start = lines.index(b"## 3. Corpus")
        end = lines.index(b"## 5. Tuning", start)
    except ValueError:
        raise vm.Invalid("E-SELECTION-DIGEST", "protocol file has no '## 3. Corpus' ... '## 5. Tuning' range") from None
    return hashlib.sha256(b"".join(line + b"\n" for line in lines[start:end])).hexdigest()


def check_selection_digest(m, facts):
    got = selection_digest(facts["protocol"])
    if m["selectionRulesDigest"] != got:
        raise vm.Invalid("E-SELECTION-DIGEST", f"manifest {m['selectionRulesDigest']}, protocol file gives {got}")


def pool_order(m, lang):
    return sorted(m["pools"][lang], key=lambda p: vm.order_key(m["selection"]["orderSalt"], p["fullName"]))


def filled(lang, exclusions):
    return {**{k: 0 for k in PATH_RULE_KEYS[lang]}, **exclusions}


def check_path_rules(m):
    for lang in LANGUAGES:
        for pos, w in enumerate(m["walks"][lang], 1):
            f = w.get("facts")
            if f is None or "eligiblePathCount" not in f:
                continue
            got = set(f.get("pathRuleExclusions", {"-": 0}))
            if not PATH_RULE_KEYS[lang] <= got or not got <= PATH_RULE_KEYS[lang] | OPTIONAL_RULE_KEYS:
                raise vm.Invalid("E-PATH-RULES", f"{lang} walk {pos} {w['fullName']}: pathRuleExclusions keys {sorted(got)}, "
                                                 f"need {sorted(PATH_RULE_KEYS[lang])}")


def check_path_counts(m, facts):
    counts = {c["position"]: c for c in facts["counts"]["positions"]}
    pinned = {c["position"]: c for c in facts["pinned"]["positions"]}
    pycounts = {c["position"]: c for c in facts["pycounts"]["positions"]}
    for lang, pos, w in [(lang, pos, w) for lang in LANGUAGES for pos, w in enumerate(m["walks"][lang], 1)]:
        f = w.get("facts")
        if f is None:
            continue
        if lang == "Python":
            rec = pycounts.get(pos)
        else:
            rec = counts.get(pos) if pos <= 35 else pinned.get(pos)
        if rec is None or rec["fullName"] != w["fullName"] or rec["revision"] != f["revision"]:
            raise vm.Invalid("E-PINNED-FACTS", f"{lang} walk {pos} {w['fullName']}: no committed recount at this revision")
        if lang == "TypeScript" and pos > 35:
            for k in ("resolvedAt", "licenceFiles", "submoduleCount", "symlinkCount"):
                if rec[k] != f[k]:
                    raise vm.Invalid("E-PINNED-FACTS", f"TypeScript walk {pos} {w['fullName']}: {k} differs from {FACT_FILES['pinned']}")
        v2 = rec["version2"]
        for k in ("eligiblePathCount", "eligiblePathBytes", "oversizePathCount"):
            if f[k] != v2[k]:
                raise vm.Invalid("E-PATH-COUNTS", f"{lang} walk {pos} {w['fullName']}: {k} {f[k]}, recount {v2[k]}")
        if filled(lang, f["pathRuleExclusions"]) != filled(lang, v2["pathRuleExclusions"]):
            raise vm.Invalid("E-PATH-COUNTS", f"{lang} walk {pos} {w['fullName']}: pathRuleExclusions "
                                              f"{f['pathRuleExclusions']}, recount {v2['pathRuleExclusions']}")


def expected_links(m, facts):
    """Section 4.1 rule 1 in walk order over the manifest's TypeScript walk: {position: (linkedTo, edge)}."""
    deps = {d["position"]: d for d in facts["dependencies"]["positions"]}
    deps.update({d["position"]: d for d in facts["pinned"]["positions"]})
    names = lambda d: {n["name"] for n in d["names"] if not (n["private"] and n["path"] != "package.json")}
    keys = lambda d: set(d["dependencyKeys"])
    pool = pool_order(m, "TypeScript")
    sel = m["selection"]
    accepted, out = [], {}
    for pos, w in enumerate(m["walks"]["TypeScript"], 1):
        if w["verdict"] == "rejected" and w.get("reason") != "dependency-linked":
            continue
        if w.get("reason") == "dependency-linked":
            # verify_manifest.check skips the walk rules for link reasons; a link rejection must first pass them.
            f = w["facts"]
            rule = vm.licence_outcome(f.get("licenceFiles", []), sel["licenceAllowlist"])
            if rule is None and f.get("eligiblePathCount", 0) < sel["minEligiblePaths"]:
                rule = "too-few-eligible-files"
            if rule is None and f.get("eligiblePathBytes", 0) > sel["maxEligiblePathBytes"]:
                rule = "eligible-bytes-over-limit"
            if rule is not None:
                raise vm.Invalid("E-LINKS", f"TypeScript walk {pos} {w['fullName']}: rejected as dependency-linked, "
                                            f"but the walk rules reject it first ({rule})")
        d = deps.get(pos)
        if d is None or d["fullName"] != w["fullName"] or d["revision"] != w["facts"]["revision"]:
            raise vm.Invalid("E-LINKS", f"TypeScript walk {pos} {w['fullName']}: no package.json facts at the pinned revision")
        for a in accepted:
            da = deps[a]
            if keys(da) & names(d):
                out[pos] = (pool[a - 1]["fullName"], (pool[a - 1]["fullName"], w["fullName"]))
            elif keys(d) & names(da):
                out[pos] = (pool[a - 1]["fullName"], (w["fullName"], pool[a - 1]["fullName"]))
            else:
                continue
            break
        else:
            accepted.append(pos)
    return out


def check_links(m, facts):
    want = expected_links(m, facts)
    got = {pos: w["linkedTo"] for pos, w in enumerate(m["walks"]["TypeScript"], 1) if w.get("reason") == "dependency-linked"}
    if got != {pos: v[0] for pos, v in want.items()}:
        raise vm.Invalid("E-LINKS", f"dependency-linked TypeScript positions {got}, section 4.1 rule 1 gives "
                                    f"{ {pos: v[0] for pos, v in want.items()} }")
    edges = sorted((e["from"], e["to"], e["declaredIn"]) for e in m["dependencyEdges"])
    if edges != sorted((a, b, "package.json") for _, (a, b) in want.values()):
        raise vm.Invalid("E-LINKS", "dependencyEdges differ from the recomputed section 4.1 rule 1 links")


def summary(m):
    """The figures verify_manifest.check returns, for a manifest whose only open status item is allowed links."""
    entries = m["entries"]
    return {"entries": len(entries),
            "digest": hashlib.sha256("".join(vm.split_lines(entries)).encode("utf-8")).hexdigest(),
            "negativeSearches": sum(n * (n - 1) // 2 for n in (
                len({e["splitGroup"] for e in entries if e["language"] == lang and e["split"] == "held-out"})
                for lang in LANGUAGES)),
            "sameDomainSearches": vm.same_domain(entries)}


def patch_module():
    vm.LANGUAGES = LANGUAGES
    vm.IGNORED_TOPICS = {"typescript", "javascript", "python", "python3", "hacktoberfest"}
    vm.REQUIRED_EXCLUDED_OWNERS = {**vm.REQUIRED_EXCLUDED_OWNERS, **EXTRA_EXCLUDED_OWNERS}


def verify(m, schema, facts):
    patch_module()
    vm.validate(m, schema, schema)
    check_queries(m)
    check_selection_digest(m, facts)
    check_path_rules(m)
    check_path_counts(m, facts)
    if m["status"] != "acquired":
        # verify_manifest.check also counts content-rule rejections as acquisition-time; their fact exists only after
        # acquisition, so refuse it here rather than let the status exception below cover it.
        for lang in LANGUAGES:
            for w in m["walks"][lang]:
                if "eligibleFileCountAfterContentRules" in w.get("facts", {}):
                    raise vm.Invalid("E-STATUS", f"{lang} {w['fullName']}: eligibleFileCountAfterContentRules in a "
                                                 "manifest that is not acquired")
    acquisition_time = [(lang, w) for lang in LANGUAGES for w in m["walks"][lang]
                        if w.get("reason") in vm.NO_FACT_REASONS | vm.LINK_REASONS]
    try:
        info = vm.check(m)
    except vm.Invalid as err:
        # The last check of verify_manifest.check: acquisition-time rejections in a manifest that is not acquired.
        # Allowed only when every one is a TypeScript dependency-linked rejection that check_links recomputes.
        if not (err.code == "E-STATUS" and str(err).startswith("E-STATUS: acquisition-time rejections")
                and all(lang == "TypeScript" and w["reason"] == "dependency-linked" for lang, w in acquisition_time)):
            raise
        info = summary(m)
    check_links(m, facts)
    return info


def load_facts(directory=HERE):
    out = {k: json.loads((directory / name).read_text(encoding="utf-8")) for k, name in FACT_FILES.items()}
    out["protocol"] = PROTOCOL.read_bytes()
    return out


def mutations(m, facts):
    """Yield (name, expected code, broken manifest, facts); each breaks one rule on the TypeScript/Python keys."""
    def mut(name, code, fn, ffn=None):
        b, fb = copy.deepcopy(m), copy.deepcopy(facts)
        fn(b)
        if ffn:
            ffn(fb)
        return name, code, b, fb

    def entry(b, lang="Python", split=None):
        return next(e for e in b["entries"] if e["language"] == lang and (split is None or e["split"] == split))

    def named(b, full):
        return next(e for e in b["entries"] if e["fullName"] == full)

    def walk(b, lang, full):
        return next(w for w in b["walks"][lang] if w["fullName"] == full)

    def fpos(fb, key, n):
        return next(d for d in fb[key]["positions"] if d["position"] == n)

    def first_rejected(b, lang):
        return next(w for w in b["walks"][lang] if w["verdict"] == "rejected" and "facts" in w
                    and w.get("reason") != "dependency-linked")

    def accept_rejected(b):
        w = first_rejected(b, "TypeScript")
        w["verdict"] = "accepted"
        w.pop("reason")

    def edge(b):
        x, y = entry(b, "TypeScript", "held-out"), entry(b, "TypeScript", "tuning")
        b["dependencyEdges"].append({"from": x["fullName"], "to": y["fullName"], "declaredIn": "package.json"})

    def swap_walk(b):
        # Python walk 35 and 36 are prefilter rejections without facts, so only the walk order is broken.
        w = b["walks"]["Python"]
        w[34], w[35] = w[35], w[34]

    def flip(b):
        e = entry(b)
        e["split"] = "tuning" if e["split"] == "held-out" else "held-out"

    def rename_group(b):
        entry(b, "TypeScript")["splitGroup"] = "someone-else"

    def py_empty_counted(b):
        # D4: a 0-byte path counted as eligible again, in the walk record and the entry alike.
        for rec in (walk(b, "Python", "huggingface/peft")["facts"], named(b, "huggingface/peft")["size"]):
            rec["eligiblePathCount"] += 1
        walk(b, "Python", "huggingface/peft")["facts"]["pathRuleExclusions"]["empty-file"] -= 1

    def py_boundary(b):
        # swisskyrepo/PayloadsAllTheThings has exactly 10 eligible paths: one 0-byte path more rejects it, even when
        # the recount, the walk record and the entry all agree.
        for rec in (walk(b, "Python", "swisskyrepo/PayloadsAllTheThings")["facts"],
                    named(b, "swisskyrepo/PayloadsAllTheThings")["size"]):
            rec["eligiblePathCount"] -= 1
        walk(b, "Python", "swisskyrepo/PayloadsAllTheThings")["facts"]["pathRuleExclusions"]["empty-file"] += 1

    def py_boundary_recount(fb):
        v2 = next(d for d in fb["pycounts"]["positions"] if d["fullName"] == "swisskyrepo/PayloadsAllTheThings")["version2"]
        v2["eligiblePathCount"] -= 1
        v2["pathRuleExclusions"]["empty-file"] += 1

    def ts_counts(full, **kw):
        def fn(b):
            f = walk(b, "TypeScript", full)["facts"]
            for k, v in kw.items():
                if k in f["pathRuleExclusions"]:
                    f["pathRuleExclusions"][k] += v
                else:
                    f[k] += v
            e = next((e for e in b["entries"] if e["fullName"] == full), None)
            if e and "eligiblePathCount" in kw:
                e["size"]["eligiblePathCount"] += kw["eligiblePathCount"]
        return fn

    def unlink_zustand(b):
        w = walk(b, "TypeScript", "pmndrs/zustand")
        w["verdict"] = "accepted"
        w.pop("reason")
        w.pop("linkedTo")
        b["dependencyEdges"] = [e for e in b["dependencyEdges"] if "pmndrs/zustand" not in (e["from"], e["to"])]

    def python_link(b):
        # A Python link rejection on a position the walk rejects anyway, so that only the status rule is broken.
        walk(b, "Python", "fishaudio/fish-speech").update(reason="dependency-linked", linkedTo="huggingface/peft")

    def vueuse_vitepress(b):
        walk(b, "TypeScript", "vueuse/vueuse").update(linkedTo="vuejs/vitepress")
        e = next(e for e in b["dependencyEdges"] if e["from"] == "vueuse/vueuse")
        e.update(**{"from": "vuejs/vitepress", "to": "vueuse/vueuse"})

    yield mut("microsoft exclusion dropped", "E-EXCLUSION-LIST", lambda b: b["exclusions"]["excludedOwners"].pop("microsoft"))
    yield mut("python exclusion dropped", "E-EXCLUSION-LIST", lambda b: b["exclusions"]["excludedOwners"].pop("python"))
    yield mut("golang exclusion dropped", "E-EXCLUSION-LIST", lambda b: b["exclusions"]["excludedOwners"].pop("golang"))
    yield mut("M3 protocol version", "E-SCHEMA", lambda b: b.update(protocolVersion="m3-eval-draft-10"))
    yield mut("older TS/PY protocol version", "E-SCHEMA", lambda b: b.update(protocolVersion="m3-eval-tspy-draft-4"))
    yield mut("draft-5 protocol version", "E-SCHEMA", lambda b: b.update(protocolVersion="m3-eval-tspy-draft-5"))
    yield mut("M3 protocol file", "E-SCHEMA", lambda b: b.update(protocol="research/drafts/evaluation-protocol.md"))
    yield mut("selection-rules version 1", "E-SCHEMA", lambda b: b.update(selectionRulesVersion=1))
    yield mut("selection-rules digest of version 1", "E-SCHEMA", lambda b: b.update(
        selectionRulesDigest="424cd883d8d0bcb0b225d6305cba1002897670e23d007243b513299c80423735"))
    yield mut("selection-rules version 2", "E-SCHEMA", lambda b: b.update(selectionRulesVersion=2))
    yield mut("selection-rules digest of version 2", "E-SCHEMA", lambda b: b.update(
        selectionRulesDigest="133709f122dfbe6a28fdc2114bd31b7ef1869250f87927a3a5f540def3402a68"))
    yield mut("selection-rules digest missing", "E-SCHEMA", lambda b: b.pop("selectionRulesDigest"))
    yield mut("protocol section 3 edited", "E-SELECTION-DIGEST", lambda b: None,
              lambda fb: fb.update(protocol=fb["protocol"].replace(b"at least **6 of the 12", b"at least **5 of the 12", 1)))
    yield mut("path rules removed", "E-SCHEMA", lambda b: b["selection"].pop("eligiblePathRules"))
    yield mut("path rule text changed", "E-SCHEMA",
              lambda b: b["selection"]["eligiblePathRules"].update(TypeScript=PATH_RULES["TypeScript"] + "; also .vue"))
    yield mut("version-1 TypeScript path rules", "E-SCHEMA", lambda b: b["selection"]["eligiblePathRules"].update(
        TypeScript=PATH_RULES["TypeScript"].split("; not .min.js")[0].replace(", .tsx, .js, .mjs, .cjs or .jsx", " or .cts")))
    yield mut("Python path rules without empty-file", "E-SCHEMA", lambda b: b["selection"]["eligiblePathRules"].update(
        Python=PATH_RULES["Python"].replace("; not 0 bytes (empty-file)", "")))
    yield mut("Python 0-byte count missing", "E-PATH-RULES",
              lambda b: walk(b, "Python", "TheAlgorithms/Python")["facts"]["pathRuleExclusions"].pop("empty-file"))
    yield mut("TypeScript minified-name count missing", "E-PATH-RULES",
              lambda b: walk(b, "TypeScript", "socketio/socket.io")["facts"]["pathRuleExclusions"].pop("minified-name"))
    yield mut("compiled-sibling recorded for Python", "E-PATH-RULES",
              lambda b: walk(b, "Python", "joke2k/faker")["facts"]["pathRuleExclusions"].update({"compiled-sibling": 0}))
    yield mut("unknown path rule", "E-SCHEMA",
              lambda b: walk(b, "Python", "joke2k/faker")["facts"]["pathRuleExclusions"].update({"tiny-file": 1}))
    yield mut("Python 0-byte path counted as eligible", "E-PATH-COUNTS", py_empty_counted)
    yield mut("Python 0-byte count differs from the recount", "E-PATH-COUNTS",
              lambda b: walk(b, "Python", "TheAlgorithms/Python")["facts"]["pathRuleExclusions"].update({"empty-file": 216}))
    yield mut("Python entry at 10 paths loses one to empty-file", "E-SIZE", py_boundary, py_boundary_recount)
    yield mut("TypeScript 0-byte path counted as eligible", "E-PATH-COUNTS",
              ts_counts("typeorm/typeorm", **{"eligiblePathCount": 0, "empty-file": 1}))
    yield mut("minified-name count changed", "E-PATH-COUNTS", ts_counts("socketio/socket.io", **{"minified-name": -6}))
    yield mut("postcss counted without compiled-sibling", "E-PATH-COUNTS",
              ts_counts("postcss/postcss", **{"eligiblePathCount": 23, "compiled-sibling": -23}))
    yield mut("catppuccin one path short in the recount", "E-PATH-COUNTS", lambda b: None,
              lambda fb: fpos(fb, "counts", 24)["version2"].update(eligiblePathCount=9))
    yield mut("walk 37 revision differs from the pinned facts", "E-PINNED-FACTS", lambda b: None,
              lambda fb: fpos(fb, "pinned", 37).update(revision="0" * 40))
    yield mut("walk 39 licence differs from the pinned facts", "E-PINNED-FACTS", lambda b: None,
              lambda fb: fpos(fb, "pinned", 39)["licenceFiles"][0].update(sha256="0" * 64))
    yield mut("private vite package counted as published", "E-LINKS", lambda b: None,
              lambda fb: next(n for n in fpos(fb, "dependencies", 14)["names"] if n["name"] == "vite").update(private=False))
    yield mut("private storybook package counted as published", "E-LINKS", lambda b: None,
              lambda fb: next(n for n in fpos(fb, "dependencies", 23)["names"] if n["name"] == "storybook").update(private=False))
    yield mut("private root zustand left out of names", "E-LINKS", lambda b: None,
              lambda fb: fpos(fb, "pinned", 38)["names"][0].update(path="sub/package.json"))
    yield mut("msw link removed from bulletproof-react facts", "E-LINKS", lambda b: None,
              lambda fb: fpos(fb, "dependencies", 18)["dependencyKeys"].remove("msw"))
    yield mut("zustand accepted despite its link", "E-WALK", unlink_zustand)
    yield mut("vueuse linked to vitepress, not the earliest link", "E-LINKS", vueuse_vitepress)
    yield mut("edge direction reversed", "E-LINKS", lambda b: b["dependencyEdges"][0].update(
        **{"from": b["dependencyEdges"][0]["to"], "to": b["dependencyEdges"][0]["from"]}))
    yield mut("edge dropped", "E-LINKS", lambda b: b["dependencyEdges"].pop())
    yield mut("Python link rejection before acquisition", "E-STATUS", python_link)
    yield mut("content-rule count in a proposed manifest", "E-STATUS",
              lambda b: walk(b, "TypeScript", "catppuccin/catppuccin")["facts"].update(eligibleFileCountAfterContentRules=9))
    yield mut("link rejection that the licence rule rejects first", "E-LINKS",
              lambda b: walk(b, "TypeScript", "alan2207/bulletproof-react")["facts"]["licenceFiles"][0].update(spdx="GPL-3.0"))
    yield mut("link rejection below the path minimum", "E-LINKS",
              lambda b: walk(b, "TypeScript", "vueuse/vueuse")["facts"].update(eligiblePathCount=9),
              lambda fb: fpos(fb, "counts", 29)["version2"].update(eligiblePathCount=9))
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


def self_test(m, schema, facts):
    verify(m, schema, facts)
    rejected, failures = 0, []
    for name, code, b, fb in mutations(m, facts):
        try:
            verify(b, schema, fb)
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
        facts = load_facts()
    except OSError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    except (ValueError, vm.Invalid) as err:
        print(f"INVALID E-JSON: {err}")
        return 1

    if selftest:
        try:
            rejected, failures = self_test(manifest, schema, facts)
        except vm.Invalid as err:
            print(f"INVALID {err}")
            return 1
        for f in failures:
            print("FAIL", f)
        print(f"self-test: manifest valid; {rejected} broken copies rejected with the expected code; {len(failures)} failures")
        return 0 if not failures else 1
    try:
        info = verify(manifest, schema, facts)
        checked = vm.recheck_licences(manifest, licence_dir) if licence_dir else None
    except vm.Invalid as err:
        print(f"INVALID {err}")
        return 1
    if checked is not None:
        print(f"licence recheck: {checked} licence files match SHA-256, length and classification")
    links = sum(1 for w in manifest["walks"]["TypeScript"] if w.get("reason") == "dependency-linked")
    print(f"VALID: {info['entries']} entries; split digest {info['digest']}; "
          f"{info['negativeSearches']} held-out negative searches; {info['sameDomainSearches']} labelled same-domain; "
          f"{links} TypeScript dependency-linked rejections recomputed from the pinned package.json files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
