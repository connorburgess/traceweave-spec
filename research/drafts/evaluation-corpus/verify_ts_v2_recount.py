#!/usr/bin/env python3
"""Check the TypeScript walk recount under selection rules version 2. Standard library only, no network.

Usage:
  python3 -I verify_ts_v2_recount.py [COUNTS [MANIFEST [DEPENDENCIES]]]   exit 0 valid, 1 invalid, 2 usage or I/O error
  python3 -I verify_ts_v2_recount.py --self-test           exit 0 when the committed files pass and every
                                                           generated broken copy is rejected with its expected code

Reads ts-v2-path-counts.json (per-extension eligible path counts at the pinned revisions, from read-only tree
listings) and manifest-proposal-ts-py.json (pool snapshot, walk order, pinned revisions, licence facts). Checks:
- R-POSITION: the counts cover walk positions 1..n of the manifest's TypeScript walk, same names and revisions;
- R-V1: the version-1 counts equal the manifest's recorded eligiblePathCount, eligiblePathBytes and
  oversizePathCount at every position (so the counting reproduces the committed walk);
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
  have no pinned facts, so the walk cannot be completed here.
Rule 7 (compiled-sibling) is the narrowed form: source siblings only, no declaration siblings.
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
EXTENSIONS = (".ts", ".mts", ".cts", ".tsx", ".js", ".mjs", ".cjs", ".jsx")
TSX_TOKENS = (".tsx", ".jsx", ".js", ".mjs", ".cjs")  # TSOD-14 / TSOD-1 (revised): routing by extension
FLOOR_MIN_FILES, FLOOR_MIN_GROUPS, FLOOR_MIN_SHARE_PERCENT = 10, 6, 20

# The recomputed walk: positions accepted under version 2, before dependency links.
ACCEPTED_V2 = [1, 2, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32]
# split -> (groups with >= 10 tsx-tokens paths, groups, tsx-tokens paths, all eligible paths)
FLOOR_V2 = {"held-out": (9, 12, 847, 2852), "tuning": (7, 12, 986, 2264)}
# The walk with dependency links (section 4.1 rule 1), within positions 1..35: accepted, and rejected as dependency-linked.
LINKED_V2 = {"accepted": [1, 2, 3, 4, 5, 7, 16, 17, 21, 24, 27, 28, 32, 34, 35],
             "rejected": [10, 11, 13, 14, 18, 22, 23, 25, 26, 29, 30]}
REPLACEMENT_LIMIT = 8


class Invalid(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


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
    names = lambda pos: {n["name"] for n in deps[pos]["names"]}
    keys = lambda pos: set(deps[pos]["dependencyKeys"])
    return bool(keys(x) & names(y) or keys(y) & names(x))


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


def verify(counts, m, dep_doc=None):
    walk = m["walks"][LANGUAGE]
    for i, c in enumerate(counts["positions"], 1):
        if c["position"] != i or i > len(walk):
            raise Invalid("R-POSITION", f"entry {i} has position {c['position']}")
        w = walk[i - 1]
        if c["fullName"] != w["fullName"] or c["revision"] != w["facts"]["revision"]:
            raise Invalid("R-POSITION", f"position {i}: {c['fullName']} @ {c['revision'][:12]} is not the manifest's")
        f, v1 = w["facts"], c["version1"]
        if (v1["eligiblePathCount"], v1["eligiblePathBytes"], v1["oversizePathCount"]) != (
                f["eligiblePathCount"], f["eligiblePathBytes"], f["oversizePathCount"]):
            raise Invalid("R-V1", f"position {i} {c['fullName']}: version-1 counts differ from the manifest")
        v2 = c["version2"]
        if tuple(v2["byExtension"]) != EXTENSIONS or sum(v2["byExtension"].values()) != v2["eligiblePathCount"]:
            raise Invalid("R-SUM", f"position {i} {c['fullName']}: per-extension counts do not sum to the total")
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
    return accepted, figures, rows, links


def mutations(counts, m, dep_doc):
    def mut(name, code, fn, dfn=None):
        c, mm, dd = copy.deepcopy(counts), copy.deepcopy(m), copy.deepcopy(dep_doc)
        fn(c, mm)
        if dfn:
            dfn(dd)
        return name, code, c, mm, dd

    def dpos(dd, n):
        return next(d for d in dd["positions"] if d["position"] == n)

    def pos(c, n):
        return c["positions"][n - 1]

    def bump_catppuccin_down(c, _):
        v = pos(c, 24)["version2"]
        v["byExtension"][".jsx"] -= 1
        v["eligiblePathCount"] -= 1

    def postcss_down(c, _):
        v = pos(c, 2)["version2"]
        v["byExtension"][".js"] -= 23
        v["eligiblePathCount"] -= 23

    def fewer_tsx(c, _):
        v = pos(c, 14)["version2"]
        v["byExtension"][".tsx"] -= 70
        v["byExtension"][".ts"] += 70

    yield mut("revision changed", "R-POSITION", lambda c, _: pos(c, 3).update(revision="0" * 40))
    yield mut("positions swapped", "R-POSITION",
              lambda c, _: c["positions"].__setitem__(slice(0, 2), [c["positions"][1], c["positions"][0]]))
    yield mut("version-1 count changed", "R-V1", lambda c, _: pos(c, 1)["version1"].update(eligiblePathCount=12))
    yield mut("extension counts do not sum", "R-SUM", lambda c, _: pos(c, 5)["version2"]["byExtension"].update({".tsx": 99}))
    yield mut("catppuccin one path short", "R-WALK", bump_catppuccin_down)
    yield mut("postcss counted with the declaration clause", "R-WALK", postcss_down)
    yield mut("byte limit lowered", "R-WALK", lambda _, mm: mm["selection"].update(maxEligiblePathBytes=4_000_000))
    yield mut("tsx moved to ts", "R-FLOOR", fewer_tsx)
    yield mut("walk truncated", "R-WALK", lambda c, _: c.update(positions=c["positions"][:30]))
    yield mut("postcss link removed from vitepress", "R-LINKS", lambda c, _: None,
              lambda dd: dpos(dd, 10)["dependencyKeys"].remove("postcss"))
    yield mut("postcss package renamed", "R-LINKS", lambda c, _: None,
              lambda dd: dpos(dd, 2)["names"][0].update(name="postcss-renamed"))
    yield mut("dependency facts missing for a position", "R-LINKS", lambda c, _: None,
              lambda dd: dd["positions"].remove(dpos(dd, 24)))


def main(argv):
    args = list(argv)
    selftest = "--self-test" in args
    if selftest:
        args.remove("--self-test")
    if len(args) > 3 or any(a.startswith("-") for a in args):
        print("usage: verify_ts_v2_recount.py [--self-test] [COUNTS [MANIFEST [DEPENDENCIES]]]", file=sys.stderr)
        return 2
    cpath = Path(args[0]) if args else HERE / "ts-v2-path-counts.json"
    mpath = Path(args[1]) if len(args) > 1 else HERE / "manifest-proposal-ts-py.json"
    try:
        counts = json.loads(cpath.read_text(encoding="utf-8"))
        m = json.loads(mpath.read_text(encoding="utf-8"))
        dpath = Path(args[2]) if len(args) > 2 else HERE / "ts-v2-dependency-facts.json"
        dep_doc = json.loads(dpath.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    try:
        accepted, figures, rows, links = verify(counts, m, dep_doc)
    except Invalid as err:
        print(f"INVALID {err}")
        return 1
    if selftest:
        failures, rejected = [], 0
        for name, code, c, mm, dd in mutations(counts, m, dep_doc):
            try:
                verify(c, mm, dd)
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
    print(f"VALID: {len(counts['positions'])} positions; version-1 counts reproduce the manifest; "
          f"version-2 walk accepts {accepted}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
