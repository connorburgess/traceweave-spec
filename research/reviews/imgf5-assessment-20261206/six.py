"""Rust and Go tw-pdq-bridge on the six declared common-luma inputs, against the recorded C++ outputs.

usage: six.py FEASIBILITY_DIR RUSTBIN GOBIN   (stdlib only)
"""
import hashlib, json, os, struct, subprocess, sys

FD, RUST, GO = sys.argv[1:4]
decl = json.load(open(os.path.join(FD, "declared-inputs.json")))
comp = {c["id"]: c for c in json.load(open(os.path.join(FD, "comparison.json")))["cases"]}
NAMES = ("orig", "rot90", "rot180", "rot270", "flipx", "flipy", "flipp", "flipm")
hd = lambda a, b: bin(int(a, 16) ^ int(b, 16)).count("1")
frames, out = [], {"cases": []}
for c in decl["cases"]:
    w, h, rule = c["width"], c["height"], c["rule"]
    vals = [float(eval(rule, {}, {"x": x, "y": y})) for y in range(h) for x in range(w)]
    f = b"TWLUMA1\0" + struct.pack("<II", w, h) + struct.pack("<%df" % len(vals), *vals)
    frames.append((c["id"], f))
res = {}
for k, b in (("rust", RUST), ("go", GO)):
    p = subprocess.run([b], input=b"".join(f for _, f in frames), capture_output=True, check=True)
    res[k] = [json.loads(l) for l in p.stdout.decode().splitlines()]
tot = {"inputs": 0, "variants": 0, "rustGoHashEqual": 0, "rustGoQualityEqual": 0, "frameSha256EqualRecorded": 0,
       "rustCppHashEqual": 0, "goCppHashEqual": 0, "rustCppQualityEqual": 0, "goCppQualityEqual": 0,
       "rustPortHashEqual": 0, "goPortHashEqual": 0}
for i, (cid, f) in enumerate(frames):
    rc = comp[cid]
    r, g = res["rust"][i], res["go"][i]
    tot["inputs"] += 1
    tot["frameSha256EqualRecorded"] += hashlib.sha256(f).hexdigest() == rc["inputSha256"]
    tot["rustGoQualityEqual"] += r["quality"] == g["quality"]
    tot["rustCppQualityEqual"] += r["quality"] == rc["cpp"]["quality"]
    tot["goCppQualityEqual"] += g["quality"] == rc["cpp"]["quality"]
    row = {"id": cid, "quality": [r["quality"], g["quality"], rc["cpp"]["quality"]], "bitsRustVsCpp": {}, "bitsGoVsCpp": {}, "bitsRustVsPort": {}}
    for n in NAMES:
        tot["variants"] += 1
        tot["rustGoHashEqual"] += r["hashes"][n] == g["hashes"][n]
        tot["rustCppHashEqual"] += r["hashes"][n] == rc["cpp"]["hashes"][n]
        tot["goCppHashEqual"] += g["hashes"][n] == rc["cpp"]["hashes"][n]
        tot["rustPortHashEqual"] += r["hashes"][n] == rc["port"]["hashes"][n]
        tot["goPortHashEqual"] += g["hashes"][n] == rc["port"]["hashes"][n]
        row["bitsRustVsCpp"][n] = hd(r["hashes"][n], rc["cpp"]["hashes"][n])
        row["bitsGoVsCpp"][n] = hd(g["hashes"][n], rc["cpp"]["hashes"][n])
        row["bitsRustVsPort"][n] = hd(r["hashes"][n], rc["port"]["hashes"][n])
    out["cases"].append(row)
out["totals"] = tot
print(json.dumps(out, indent=1))
