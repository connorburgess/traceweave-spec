#!/usr/bin/env python3
"""Check the TypeScript walk recount under selection rules version 2. Standard library only, no network.

Usage:
  python3 -I verify_ts_v2_recount.py [COUNTS [MANIFEST]]   exit 0 valid, 1 invalid, 2 usage or I/O error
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
Dependency links (section 4.1) need package.json contents, which this check does not read.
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
ACCEPTED_V2 = [1, 3, 4, 5, 7, 10, 11, 13, 14, 16, 17, 18, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 34]
# split -> (groups with >= 10 tsx-tokens paths, groups, tsx-tokens paths, all eligible paths)
FLOOR_V2 = {"held-out": (9, 12, 844, 2849), "tuning": (7, 12, 967, 2814)}


class Invalid(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


def order_key(salt, name):
    return hashlib.sha256((salt + name.lower()).encode("utf-8")).hexdigest()


def walk_v2(counts, m):
    sel, exc = m["selection"], m["exclusions"]["excludedOwners"]
    pool = sorted(m["pools"][LANGUAGE], key=lambda p: order_key(sel["orderSalt"], p["fullName"]))
    by_pos = {c["position"]: c for c in counts["positions"]}
    walk = m["walks"][LANGUAGE]
    accepted, owners = [], set()
    for pos, p in enumerate(pool, 1):
        if len(accepted) == m["selection"]["targetPerLanguage"]:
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
        accepted.append(pos)
        owners.add(owner)
    if len(accepted) < m["selection"]["targetPerLanguage"]:
        raise Invalid("R-WALK", f"only {len(accepted)} acceptances within the counted positions")
    return accepted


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


def verify(counts, m):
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
    return accepted, figures, rows


def mutations(counts, m):
    def mut(name, code, fn):
        c, mm = copy.deepcopy(counts), copy.deepcopy(m)
        fn(c, mm)
        return name, code, c, mm

    def pos(c, n):
        return c["positions"][n - 1]

    def bump_catppuccin_down(c, _):
        v = pos(c, 24)["version2"]
        v["byExtension"][".jsx"] -= 1
        v["eligiblePathCount"] -= 1

    def postcss_up(c, _):
        v = pos(c, 2)["version2"]
        v["byExtension"][".js"] += 23
        v["eligiblePathCount"] += 23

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
    yield mut("postcss counted without compiled-sibling", "R-WALK", postcss_up)
    yield mut("byte limit lowered", "R-WALK", lambda _, mm: mm["selection"].update(maxEligiblePathBytes=4_000_000))
    yield mut("tsx moved to ts", "R-FLOOR", fewer_tsx)
    yield mut("walk truncated", "R-WALK", lambda c, _: c.update(positions=c["positions"][:30]))


def main(argv):
    args = list(argv)
    selftest = "--self-test" in args
    if selftest:
        args.remove("--self-test")
    if len(args) > 2 or any(a.startswith("-") for a in args):
        print("usage: verify_ts_v2_recount.py [--self-test] [COUNTS [MANIFEST]]", file=sys.stderr)
        return 2
    cpath = Path(args[0]) if args else HERE / "ts-v2-path-counts.json"
    mpath = Path(args[1]) if len(args) > 1 else HERE / "manifest-proposal-ts-py.json"
    try:
        counts = json.loads(cpath.read_text(encoding="utf-8"))
        m = json.loads(mpath.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    try:
        accepted, figures, rows = verify(counts, m)
    except Invalid as err:
        print(f"INVALID {err}")
        return 1
    if selftest:
        failures, rejected = [], 0
        for name, code, c, mm in mutations(counts, m):
            try:
                verify(c, mm)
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
    print(f"VALID: {len(counts['positions'])} positions; version-1 counts reproduce the manifest; "
          f"version-2 walk accepts {accepted}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
