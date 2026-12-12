"""Independent mutations of the TS/Py manifest, each run through verify_manifest_ts_py.py as a subprocess."""
import copy, json, subprocess, sys, tempfile, os
D = sys.argv[1]
base = json.load(open(os.path.join(D, "manifest-proposal-ts-py.json")))
def ent(b, lang, split):
    return next(e for e in b["entries"] if e["language"] == lang and e["split"] == split)
cases = []
def case(name, f):
    cases.append((name, f))
case("microsoft exclusion dropped", lambda b: b["exclusions"]["excludedOwners"].pop("microsoft"))
case("golang exclusion dropped", lambda b: b["exclusions"]["excludedOwners"].pop("golang"))
case("eligiblePathRules removed", lambda b: b["selection"].pop("eligiblePathRules"))
case("Python query relabelled Go", lambda b: b["selection"]["queries"].__setitem__("Python", b["selection"]["queries"]["Python"].replace("language:Python", "language:Go")))
case("Go pool key added", lambda b: b["pools"].__setitem__("Go", []))
case("declaredIn go.mod", lambda b: b["dependencyEdges"].append({"from": "a/b", "to": "c/d", "declaredIn": "go.mod"}))
case("edge between two accepted TS entries", lambda b: b["dependencyEdges"].append({"from": ent(b,"TypeScript","held-out")["fullName"], "to": ent(b,"TypeScript","tuning")["fullName"], "declaredIn": "package.json"}))
case("walk positions 2 and 3 swapped (Python)", lambda b: b["walks"]["Python"].__setitem__(slice(1,3), b["walks"]["Python"][2:0:-1]))
case("Python walk truncated after 23 acceptances", lambda b: b["walks"]["Python"].pop())
case("entry topics differ from pool", lambda b: ent(b,"Python","tuning")["topics"].append("x"))
case("totals altered", lambda b: b["totals"]["Python/tuning"].__setitem__("eligiblePathBytes", 1))
case("acquisition-time verdict in proposed manifest", lambda b: b["walks"]["TypeScript"][1].update({"verdict": "rejected", "reason": "tree-truncated"}) or b["walks"]["TypeScript"][1].pop("facts"))
case("entry language set to Go", lambda b: ent(b,"TypeScript","tuning").__setitem__("language", "Go"))
case("pool entry marked fork", lambda b: b["pools"]["TypeScript"][0].__setitem__("fork", True))
case("licence file spdx changed in entry only", lambda b: ent(b,"Python","held-out")["licence"]["files"][0].__setitem__("spdx", "ISC"))
case("split group renamed", lambda b: ent(b,"Python","held-out").__setitem__("splitGroup", "other"))
case("unmodified copy", lambda b: None)
for name, f in cases:
    b = copy.deepcopy(base); f(b)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
        json.dump(b, t); p = t.name
    r = subprocess.run([sys.executable, "-I", os.path.join(D, "verify_manifest_ts_py.py"), p], capture_output=True, text=True)
    os.unlink(p)
    print(f"{r.returncode}  {name}: {(r.stdout or r.stderr).strip()[:150]}")
