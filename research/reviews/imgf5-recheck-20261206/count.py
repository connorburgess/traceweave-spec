import json, sys, itertools
N = ("orig","rot90","rot180","rot270","flipx","flipy","flipp","flipm")
def hd(a,b): return bin(int(a,16)^int(b,16)).count("1")
for path in sys.argv[1:]:
    recs = [json.loads(l) for l in open(path)]
    out = {"inputs": len(recs)}; diffs = []
    for a, b in itertools.combinations(("rust","go","cpp","ref"), 2):
        he = hc = qe = qc = 0
        for r in recs:
            ra, rb = r[a], r[b]
            if ra.get("quality") is not None and rb.get("quality") is not None:
                qc += 1; qe += ra["quality"] == rb["quality"]
            ha, hb = ra.get("hashes") or {}, rb.get("hashes") or {}
            for n in N:
                if n in ha and n in hb:
                    hc += 1
                    if ha[n] == hb[n]: he += 1
                    else: diffs.append((a, b, r["id"], n, hd(ha[n], hb[n]), ra["quality"]))
        out[f"{a}-{b}"] = f"hash {he}/{hc} quality {qe}/{qc}"
    print(path.split("/")[-1], json.dumps(out, indent=0))
    for d in diffs: print("  diff", d)
