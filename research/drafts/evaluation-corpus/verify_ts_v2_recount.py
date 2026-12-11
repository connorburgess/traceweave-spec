#!/usr/bin/env python3
"""Check the TypeScript walk recount under selection rules version 2. Standard library only, no network.

Usage:
  python3 -I verify_ts_v2_recount.py [COUNTS [MANIFEST [DEPENDENCIES]]]   exit 0 valid, 1 invalid, 2 usage or I/O error
  python3 -I verify_ts_v2_recount.py --self-test           exit 0 when the committed files pass and every
                                                           generated broken copy is rejected with its expected code
  python3 -I verify_ts_v2_recount.py --v1-manifest PATH     also check the version-1 counts against the version-1
                                                           manifest, given as a file whose SHA-256 must equal
                                                           V1_MANIFEST_SHA256 (manifest-proposal-ts-py.json at
                                                           roadmap-v2 960fdb0, for example from git show)

Reads ts-v2-path-counts.json (per-extension eligible path counts at the pinned revisions, from read-only tree
listings) and manifest-proposal-ts-py.json (pool snapshot, walk order, pinned revisions, licence facts). Checks:
- R-POSITION: the counts cover walk positions 1..n of the manifest's TypeScript walk, same names and revisions;
- R-V1: the counts of the selection-rules version the manifest pins equal the manifest's recorded
  eligiblePathCount, eligiblePathBytes and oversizePathCount at every position (so the counting reproduces the
  committed walk): the version-1 counts against the version-1 manifest (git history up to the regeneration, for
  example roadmap-v2 at 960fdb0), the version-2 counts against the regenerated manifest (selectionRulesVersion 2,
  or 3, whose path rules are version 2's; any other value is R-V1), whose adapter verify_manifest_ts_py.py checks
  the same equality with the path-rule exclusions (E-PATH-COUNTS).
  Against a version-2 manifest this repeats the adapter's check on purpose, so that this checker stands alone;
  the version-1 reproduction is then checked with --v1-manifest (R-V1 as well);
- R-SUM: the version-2 per-extension counts sum to the version-2 eligiblePathCount;
- R-WALK: the walk recomputed under version 2 (owner exclusions, list marker, one repository per owner, licence
  outcome from the recorded licence files, at least minEligiblePaths eligible paths, at most maxEligiblePathBytes)
  equals ACCEPTED_V2 below, and reaches 24 acceptances inside the counted positions;
- R-FLOOR: the provisional split (protocol section 4.2) of that list and the coverage figures of protocol section
  3.4 equal FLOOR_V2 below, with tsx-tokens files counted by extension as the TypeScript profile's TSOD-14 routes
  them: .tsx, .jsx, .js, .mjs and .cjs to tsx-tokens; .ts, .mts and .cts to ts-tokens. Path counts only: the
  content rules of section 3.3 are applied at acquisition and can lower them.
- R-LINKS: the dependency rule of section 4.1 rule 1 applied in walk order to the version-2 walk, from
  ts-v2-dependency-facts.json (names and dependency keys of every counted package.json at the pinned revisions):
  a position linked to an earlier accepted one is rejected and the walk continues. The accepted and rejected
  positions within the counted positions equal LINKED_V2 below. Positions after the counted ones (walk 36 onward)
  are not in COUNTS: their pinned facts (2026-12-11) are in ts-v2-walk-36-40.json, which verify_manifest_ts_py.py
  checks; this checker continues the walk only on the provisional facts below.
- R-CONTINUE: the walk continued from position 36 with the provisional facts of ts-v2-walk-36-55.json (licence by
  GitHub's detection), until 24 acceptances; the added positions equal CONTINUED_V2, and the coverage figures of
  section 3.4 for the resulting provisional split, per profile and per extension group, equal FLOOR_CONTINUED_V2.
  These are the provisional figures as frozen in protocol section 4.3 (held-out 3,302 paths); the pinned facts give
  3,304, because xyflow/xyflow's pinned head has two more .ts paths.
Rule 7 (compiled-sibling) includes declaration siblings (s.d.ts, s.d.mts, s.d.cts). A package.json below the
repository root whose private field is true contributes no name (section 4.1 rule 1, version 2); the root
package.json always does.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify_manifest as vm  # noqa: E402

LANGUAGE = "TypeScript"
V1_MANIFEST_SHA256 = "2454cfb5d85c93931f81da066e54fae5c56cdb7ca4b8ed89803953f566904457"
EXTENSIONS = (".ts", ".mts", ".cts", ".tsx", ".js", ".mjs", ".cjs", ".jsx")
TSX_TOKENS = (".tsx", ".jsx", ".js", ".mjs", ".cjs")  # TSOD-14 / TSOD-1 (revised): routing by extension
FLOOR_MIN_FILES, FLOOR_MIN_GROUPS, FLOOR_MIN_SHARE_PERCENT = 10, 6, 20

# The recomputed walk: positions accepted under version 2, before dependency links.
ACCEPTED_V2 = [1, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 34]
# split -> (groups with >= 10 tsx-tokens paths, groups, tsx-tokens paths, all eligible paths)
FLOOR_V2 = {"held-out": (9, 12, 844, 2849), "tuning": (7, 12, 967, 2814)}
# The walk with dependency links (section 4.1 rule 1), within positions 1..35: accepted, and rejected as dependency-linked.
LINKED_V2 = {"accepted": [1, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 21, 23, 24, 25, 26, 27, 28, 32, 34, 35],
             "rejected": [18, 22, 29, 30]}
REPLACEMENT_LIMIT = 8
CONTINUED_V2 = [37, 39, 40]
GROUPS = {"tsx-tokens": TSX_TOKENS, "TSX/JSX": (".tsx", ".jsx"), "JavaScript": (".js", ".mjs", ".cjs")}
# split -> group -> (groups with >= 10 paths of the group, its paths, all eligible paths), for the continued walk
FLOOR_CONTINUED_V2 = {
    "held-out": {"tsx-tokens": (10, 1248, 3302), "TSX/JSX": (9, 1006, 3302), "JavaScript": (5, 242, 3302)},
    "tuning": {"tsx-tokens": (7, 1199, 3888), "TSX/JSX": (5, 1100, 3888), "JavaScript": (3, 99, 3888)},
}
ALLOWED_GITHUB_LICENCES = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "Zlib", "0BSD", "Unlicense"}


class Invalid(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def rules_key(m):
    """The recount the manifest's walk facts must reproduce: version 1 before the regeneration, version 2 after.
    Selection rules version 3 changes only the exclusion bound (protocol section 3.3), not the path rules, so a
    version-3 manifest reproduces the version-2 counts."""
    version = m.get("selectionRulesVersion")
    if version is None:
        return "version1"
    if version in (2, 3):
        return "version2"
    raise Invalid("R-V1", f"selectionRulesVersion {version!r} is not 2 or 3 (version 1 manifests carry none)")


def order_key(salt, name):
    return hashlib.sha256((salt + name.lower()).encode("utf-8")).hexdigest()


def walk_v2(counts, m, deps=None):
    sel, exc = m["selection"], m["exclusions"]["excludedOwners"]
    pool = sorted(m["pools"][LANGUAGE], key=lambda p: order_key(sel["orderSalt"], p["fullName"]))
    by_pos = {c["position"]: c for c in counts["positions"]}
    walk = m["walks"][LANGUAGE]
    accepted, owners, rejected = [], set(), []
    for pos, p in enumerate(pool, 1):
        if len(accepted) == m["selection"]["targetPerLanguage"]:
            break
        if deps is not None and pos not in by_pos:
            break
        owner = p["owner"].lower()
        if owner in exc or sel["listMarker"] in p["name"].lower() or any(sel["listMarker"] in t.lower() for t in p["topics"]):
            continue
        if owner in owners:
            continue
        if pos not in by_pos:
            raise Invalid("R-WALK", f"walk needs position {pos} ({p['fullName']}), which is not counted")
        if vm.licence_outcome(walk[pos - 1]["facts"]["licenceFiles"], sel["licenceAllowlist"]) is not None:
            continue
        v2 = by_pos[pos]["version2"]
        if v2["eligiblePathCount"] < sel["minEligiblePaths"] or v2["eligiblePathBytes"] > sel["maxEligiblePathBytes"]:
            continue
        if deps is not None and any(linked(deps, a, pos) for a in accepted):
            rejected.append(pos)
            continue
        accepted.append(pos)
        owners.add(owner)
    if deps is not None:
        return accepted, rejected
    if len(accepted) < m["selection"]["targetPerLanguage"]:
        raise Invalid("R-WALK", f"only {len(accepted)} acceptances within the counted positions")
    return accepted


def linked(deps, x, y):
    """Section 4.1 rule 1, symmetric: a dependency key of one side equals a package name of the other."""
    if x not in deps or y not in deps:
        raise Invalid("R-LINKS", f"no dependency facts for walk position {x if x not in deps else y}")
    names = lambda pos: {n["name"] for n in deps[pos]["names"] if not (n["private"] and n["path"] != "package.json")}
    keys = lambda pos: set(deps[pos]["dependencyKeys"])
    return bool(keys(x) & names(y) or keys(y) & names(x))


def continue_walk(m, deps, accepted, cont):
    """Walk from position 36 with the provisional facts; licence by GitHub's detection (provisional)."""
    sel = m["selection"]
    pool = sorted(m["pools"][LANGUAGE], key=lambda p: order_key(sel["orderSalt"], p["fullName"]))
    owners = {pool[a - 1]["owner"].lower() for a in accepted}
    by_pos = {c["position"]: c for c in cont["positions"]}
    acc, added = list(accepted), []
    for pos in range(36, len(pool) + 1):
        if len(acc) == sel["targetPerLanguage"]:
            break
        if pos not in by_pos:
            raise Invalid("R-CONTINUE", f"continued walk needs position {pos}, which has no provisional facts")
        c, p = by_pos[pos], pool[pos - 1]
        if c["fullName"] != p["fullName"]:
            raise Invalid("R-CONTINUE", f"position {pos} is {p['fullName']}, not {c['fullName']}")
        owner = p["owner"].lower()
        if (owner in m["exclusions"]["excludedOwners"] or sel["listMarker"] in p["name"].lower()
                or any(sel["listMarker"] in t.lower() for t in p["topics"]) or owner in owners):
            continue
        if c["githubDetectedLicence"] not in ALLOWED_GITHUB_LICENCES:
            continue
        v2 = c["version2"]
        if v2["eligiblePathCount"] < sel["minEligiblePaths"] or v2["eligiblePathBytes"] > sel["maxEligiblePathBytes"]:
            continue
        deps[pos] = c
        if any(linked(deps, a, pos) for a in acc):
            continue
        acc.append(pos)
        added.append(pos)
        owners.add(owner)
    return acc, added


def group_floor(m, ext_by_pos, total_by_pos, name_by_pos, accepted):
    salt = m["split"]["salt"]
    groups = sorted(accepted, key=lambda pos: vm.split_key(salt, LANGUAGE, name_by_pos[pos].split("/")[0]))
    half = len(groups) // 2
    out = {}
    for split, members in (("held-out", groups[:half]), ("tuning", groups[half:])):
        total = sum(total_by_pos[p] for p in members)
        out[split] = {}
        for g, exts in GROUPS.items():
            v = [sum(ext_by_pos[p][e] for e in exts) for p in members]
            out[split][g] = (sum(1 for x in v if x >= FLOOR_MIN_FILES), sum(v), total)
    return out


def floor(counts, m, accepted):
    salt = m["split"]["salt"]
    by_pos = {c["position"]: c for c in counts["positions"]}
    groups = sorted(accepted, key=lambda pos: vm.split_key(salt, LANGUAGE, by_pos[pos]["fullName"].split("/")[0]))
    half = len(groups) // 2
    out, rows = {}, {}
    for split, members in (("held-out", groups[:half]), ("tuning", groups[half:])):
        tsx = [sum(by_pos[p]["version2"]["byExtension"][e] for e in TSX_TOKENS) for p in members]
        total = sum(by_pos[p]["version2"]["eligiblePathCount"] for p in members)
        out[split] = (sum(1 for t in tsx if t >= FLOOR_MIN_FILES), len(members), sum(tsx), total)
        rows[split] = [(p, by_pos[p]["fullName"], t) for p, t in zip(members, tsx)]
    return out, rows


def verify_positions(counts, m):
    """R-POSITION, R-V1 and R-SUM against one manifest, with the counts of the rules version it pins."""
    walk = m["walks"][LANGUAGE]
    for i, c in enumerate(counts["positions"], 1):
        if c["position"] != i or i > len(walk):
            raise Invalid("R-POSITION", f"entry {i} has position {c['position']}")
        w = walk[i - 1]
        if c["fullName"] != w["fullName"] or c["revision"] != w["facts"]["revision"]:
            raise Invalid("R-POSITION", f"position {i}: {c['fullName']} @ {c['revision'][:12]} is not the manifest's")
        f, v1 = w["facts"], c[rules_key(m)]
        if (v1["eligiblePathCount"], v1["eligiblePathBytes"], v1["oversizePathCount"]) != (
                f["eligiblePathCount"], f["eligiblePathBytes"], f["oversizePathCount"]):
            raise Invalid("R-V1", f"position {i} {c['fullName']}: {rules_key(m)} counts differ from the manifest")
        v2 = c["version2"]
        if tuple(v2["byExtension"]) != EXTENSIONS or sum(v2["byExtension"].values()) != v2["eligiblePathCount"]:
            raise Invalid("R-SUM", f"position {i} {c['fullName']}: per-extension counts do not sum to the total")


def verify(counts, m, dep_doc=None, cont=None):
    walk = m["walks"][LANGUAGE]
    verify_positions(counts, m)
    accepted = walk_v2(counts, m)
    if accepted != ACCEPTED_V2:
        raise Invalid("R-WALK", f"recomputed accepted positions {accepted}, expected {ACCEPTED_V2}")
    figures, rows = floor(counts, m, accepted)
    if figures != FLOOR_V2:
        raise Invalid("R-FLOOR", f"coverage figures {figures}, expected {FLOOR_V2}")
    links = None
    if dep_doc is not None:
        deps = {}
        for d in dep_doc["positions"]:
            w = walk[d["position"] - 1]
            if d["fullName"] != w["fullName"] or d["revision"] != w["facts"]["revision"]:
                raise Invalid("R-LINKS", f"dependency facts for position {d['position']} are not the manifest's")
            deps[d["position"]] = d
        acc, rej = walk_v2(counts, m, deps)
        links = {"accepted": acc, "rejected": rej}
        if links != LINKED_V2:
            raise Invalid("R-LINKS", f"walk with dependency links {links}, expected {LINKED_V2}")
        if cont is not None:
            full, added = continue_walk(m, deps, acc, cont)
            if added != CONTINUED_V2:
                raise Invalid("R-CONTINUE", f"continued walk adds {added}, expected {CONTINUED_V2}")
            ext = {c["position"]: c["version2"]["byExtension"] for c in counts["positions"] + cont["positions"]}
            tot = {c["position"]: c["version2"]["eligiblePathCount"] for c in counts["positions"] + cont["positions"]}
            nm = {c["position"]: c["fullName"] for c in counts["positions"] + cont["positions"]}
            gf = group_floor(m, ext, tot, nm, full)
            if gf != FLOOR_CONTINUED_V2:
                raise Invalid("R-CONTINUE", f"continued coverage {gf}, expected {FLOOR_CONTINUED_V2}")
            links["continued"], links["floor"] = full, gf
    return accepted, figures, rows, links


def mutations(counts, m, dep_doc, cont):
    def mut(name, code, fn, dfn=None, cfn=None):
        c, mm, dd, cc = copy.deepcopy(counts), copy.deepcopy(m), copy.deepcopy(dep_doc), copy.deepcopy(cont)
        fn(c, mm)
        if dfn:
            dfn(dd)
        if cfn:
            cfn(cc)
        return name, code, c, mm, dd, cc

    def cpos(cc, n):
        return next(d for d in cc["positions"] if d["position"] == n)

    def dpos(dd, n):
        return next(d for d in dd["positions"] if d["position"] == n)

    def pos(c, n):
        return c["positions"][n - 1]

    def follow(mm, n, delta):
        # Against the regenerated manifest the walk facts carry the version-2 counts: change them alike, so that
        # the mutation breaks the walk rule it names and not R-V1.
        if rules_key(mm) == "version2":
            mm["walks"][LANGUAGE][n - 1]["facts"]["eligiblePathCount"] += delta

    def bump_catppuccin_down(c, mm):
        v = pos(c, 24)["version2"]
        v["byExtension"][".jsx"] -= 1
        v["eligiblePathCount"] -= 1
        follow(mm, 24, -1)

    def postcss_up(c, mm):
        v = pos(c, 2)["version2"]
        v["byExtension"][".js"] += 23
        v["eligiblePathCount"] += 23
        follow(mm, 2, 23)

    def fewer_tsx(c, _):
        v = pos(c, 14)["version2"]
        v["byExtension"][".tsx"] -= 70
        v["byExtension"][".ts"] += 70

    yield mut("revision changed", "R-POSITION", lambda c, _: pos(c, 3).update(revision="0" * 40))
    yield mut("positions swapped", "R-POSITION",
              lambda c, _: c["positions"].__setitem__(slice(0, 2), [c["positions"][1], c["positions"][0]]))
    yield mut("pinned version's count changed", "R-V1", lambda c, mm: pos(c, 1)[rules_key(mm)].update(eligiblePathCount=12))
    yield mut("unknown selection-rules version", "R-V1", lambda _, mm: mm.update(selectionRulesVersion=4))
    yield mut("extension counts do not sum", "R-SUM", lambda c, _: pos(c, 5)["version2"]["byExtension"].update({".tsx": 99}))
    yield mut("catppuccin one path short", "R-WALK", bump_catppuccin_down)
    yield mut("postcss counted without the declaration clause", "R-WALK", postcss_up)
    yield mut("byte limit lowered", "R-WALK", lambda _, mm: mm["selection"].update(maxEligiblePathBytes=4_000_000))
    yield mut("tsx moved to ts", "R-FLOOR", fewer_tsx)
    yield mut("walk truncated", "R-WALK", lambda c, _: c.update(positions=c["positions"][:30]))
    yield mut("msw link removed from bulletproof-react", "R-LINKS", lambda c, _: None,
              lambda dd: dpos(dd, 18)["dependencyKeys"].remove("msw"))
    yield mut("private vite package counted as published", "R-LINKS", lambda c, _: None,
              lambda dd: next(n for n in dpos(dd, 14)["names"] if n["name"] == "vite").update(private=False))
    yield mut("dependency facts missing for a position", "R-LINKS", lambda c, _: None,
              lambda dd: dd["positions"].remove(dpos(dd, 24)))
    yield mut("root private zustand left out of names", "R-CONTINUE", lambda c, _: None, None,
              lambda cc: cpos(cc, 38)["names"][0].update(path="sub/package.json"))
    yield mut("naive-ui licence unclassified", "R-CONTINUE", lambda c, _: None, None,
              lambda cc: cpos(cc, 39).update(githubDetectedLicence="NOASSERTION"))
    yield mut("lx-music-mobile tsx moved to ts", "R-CONTINUE", lambda c, _: None, None,
              lambda cc: cpos(cc, 40)["version2"]["byExtension"].update({".tsx": 0}))


def main(argv):
    args = list(argv)
    selftest = "--self-test" in args
    if selftest:
        args.remove("--self-test")
    v1_path = None
    if "--v1-manifest" in args:
        i = args.index("--v1-manifest")
        if i + 1 >= len(args):
            print("usage: verify_ts_v2_recount.py [--self-test] [--v1-manifest PATH] [COUNTS [MANIFEST [DEPENDENCIES]]]",
                  file=sys.stderr)
            return 2
        v1_path = Path(args[i + 1])
        del args[i:i + 2]
    if len(args) > 3 or any(a.startswith("-") for a in args):
        print("usage: verify_ts_v2_recount.py [--self-test] [--v1-manifest PATH] [COUNTS [MANIFEST [DEPENDENCIES]]]",
              file=sys.stderr)
        return 2
    cpath = Path(args[0]) if args else HERE / "ts-v2-path-counts.json"
    mpath = Path(args[1]) if len(args) > 1 else HERE / "manifest-proposal-ts-py.json"
    try:
        counts = json.loads(cpath.read_text(encoding="utf-8"))
        m = json.loads(mpath.read_text(encoding="utf-8"))
        dpath = Path(args[2]) if len(args) > 2 else HERE / "ts-v2-dependency-facts.json"
        dep_doc = json.loads(dpath.read_text(encoding="utf-8"))
        cont = json.loads((HERE / "ts-v2-walk-36-55.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    try:
        v1_bytes = v1_path.read_bytes() if v1_path else None
    except OSError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    try:
        if v1_bytes is not None:
            if hashlib.sha256(v1_bytes).hexdigest() != V1_MANIFEST_SHA256:
                raise Invalid("R-V1", f"{v1_path} is not the version-1 manifest (SHA-256 differs from {V1_MANIFEST_SHA256})")
            m1 = json.loads(v1_bytes.decode("utf-8"))
            if rules_key(m1) != "version1":
                raise Invalid("R-V1", f"{v1_path} does not pin selection rules version 1")
            verify_positions(counts, m1)
        accepted, figures, rows, links = verify(counts, m, dep_doc, cont)
    except Invalid as err:
        print(f"INVALID {err}")
        return 1
    if selftest:
        failures, rejected = [], 0
        for name, code, c, mm, dd, cc in mutations(counts, m, dep_doc, cont):
            try:
                verify(c, mm, dd, cc)
                failures.append(f"{name}: accepted, expected {code}")
            except Invalid as err:
                if err.code == code:
                    rejected += 1
                else:
                    failures.append(f"{name}: {err.code}, expected {code}")
        for f in failures:
            print("FAIL", f)
        print(f"self-test: files valid; {rejected} broken copies rejected with the expected code; {len(failures)} failures")
        return 0 if not failures else 1
    for split, members in rows.items():
        g, n, t, a = figures[split]
        met = g >= FLOOR_MIN_GROUPS and t * 100 >= FLOOR_MIN_SHARE_PERCENT * a
        print(f"{split}: {g} of {n} groups with >= {FLOOR_MIN_FILES} tsx-tokens paths; tsx-tokens paths {t} of {a} "
              f"({100 * t / a:.1f}%); floor {'met' if met else 'not met'} at path level")
        for p, name, tsx in members:
            print(f"  walk {p:2d}  {name:40s} tsx-tokens {tsx}")
    over = len(links["rejected"]) > REPLACEMENT_LIMIT
    print(f"with dependency links: accepted within the counted positions {links['accepted']} ({len(links['accepted'])}); "
          f"rejected as dependency-linked {links['rejected']} ({len(links['rejected'])}"
          f"{', over the limit of ' + str(REPLACEMENT_LIMIT) + ' replacements' if over else ''})")
    print(f"continued from walk 36 (provisional pins and licences): adds {CONTINUED_V2}; "
          "figures below are provisional, as frozen in protocol section 4.3")
    for split, row in links["floor"].items():
        print(f"  {split}: " + "; ".join(f"{g} {k} of 12 groups >= {FLOOR_MIN_FILES}, {t} of {a} ({100 * t / a:.1f}%), "
                                         f"{'met' if k >= FLOOR_MIN_GROUPS and t * 100 >= FLOOR_MIN_SHARE_PERCENT * a else 'not met'}"
                                         for g, (k, t, a) in row.items()))
    if v1_bytes is not None:
        print(f"version1 counts reproduce the version-1 manifest {v1_path} (SHA-256 {V1_MANIFEST_SHA256[:12]}...)")
    print(f"VALID: {len(counts['positions'])} positions; {rules_key(m)} counts reproduce the manifest; "
          f"version-2 walk accepts {accepted}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
