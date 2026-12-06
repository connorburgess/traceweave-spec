"""IMGF.5 small agreement check: Rust vs Go tw-pdq-bridge on identical decoded RGB frames.

usage: agree.py vectors|synthetic EXPDIR DATADIR RUSTBIN GOBIN OUTJSONL [CPPBIN]
EXPDIR = research/experiments/image-fingerprint in the spec worktree (twimg, vectors, results).
Each frame is written to both bridges in lockstep; one JSONL record per input.
"""
import hashlib, json, os, struct, subprocess, sys, time

mode, EXP, DATA, RUST, GO, OUT = sys.argv[1:7]
CPP = sys.argv[7] if len(sys.argv) > 7 else None
sys.path.insert(0, EXP)
import numpy as np  # noqa: E402
from twimg import generator, transforms  # noqa: E402
from twimg.decode import decode  # noqa: E402
from twimg.pdq_np import luma_from_rgb, pdq_from_luma  # noqa: E402

NAMES = ("orig", "rot90", "rot180", "rot270", "flipx", "flipy", "flipp", "flipm")


def hd(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def frame(rgb):
    h, w = rgb.shape[:2]
    return b"TWRGB1\0\0" + struct.pack("<II", w, h) + np.ascontiguousarray(rgb, np.uint8).tobytes()


BINS = (("rust", RUST), ("go", GO)) + ((("cpp", CPP),) if CPP else ())
procs = {k: subprocess.Popen([b], stdin=subprocess.PIPE, stdout=subprocess.PIPE) for k, b in BINS}


def run(rgb):
    f = frame(rgb)
    res = {}
    for k, p in procs.items():
        p.stdin.write(f)
        p.stdin.flush()
        line = p.stdout.readline()
        if not line:
            raise SystemExit(f"{k} bridge ended early")
        res[k] = json.loads(line)
    return res


def inputs():
    if mode == "vectors":
        ref = json.load(open(os.path.join(EXP, "vectors", "pdq-reference.json")))
        for f in ref["files"]:
            data = open(os.path.join(DATA, f["path"]), "rb").read()
            assert hashlib.sha256(data).hexdigest() == f["sha256"], f["path"]
            rgb, _ = decode(data)
            h, q = pdq_from_luma(luma_from_rgb(rgb), dihedral=True)
            yield f["path"], data, rgb, {"quality": q, "hashes": h}, None
    else:
        recs = {}
        for name in ("catalogue.json",):
            cat = json.load(open(os.path.join(EXP, "results", "e-img-f-2", "full-1", name)))
            for e in cat["artifacts"]:
                recs[e["id"]] = e
        for line in open(os.path.join(EXP, "results", "e-img-f-2", "full-1", "queries.jsonl")):
            q = json.loads(line)
            recs[q["id"]] = q
        def rec_ref(r):
            p = r["pdq"]
            return {"quality": p.get("quality"), "hashes": p.get("hashes") or ({"orig": p["hash"]} if "hash" in p else None)}
        for seed in range(0, 100):
            rgb0 = generator.generate(seed)
            eid = f"s{seed:07d}"
            data = transforms.encode_original(rgb0)
            yield eid, data, decode(data)[0], rec_ref(recs[eid]), recs[eid]["sha256"]
            for t in transforms.TRANSFORMS:
                qid = f"{eid}.{t}"
                data = transforms.apply(t, rgb0)
                yield qid, data, decode(data)[0], rec_ref(recs[qid]), recs[qid]["sha256"]
        for seed in range(100, 200):
            rgb0 = generator.generate(seed)
            qid = f"s{seed:07d}.neg"
            data = transforms.encode_original(rgb0)
            yield qid, data, decode(data)[0], rec_ref(recs[qid]), recs[qid]["sha256"]


t0 = time.time()
n = 0
tot = {"inputs": 0, "rustGoHashEqual": 0, "rustGoHashCompared": 0, "rustGoQualityEqual": 0,
       "refHashEqualRust": 0, "refHashEqualGo": 0, "refHashCompared": 0,
       "refQualityEqualRust": 0, "refQualityEqualGo": 0, "refQualityCompared": 0,
       "bytesSha256EqualRecorded": 0, "bytesSha256Compared": 0}
if CPP:
    tot.update({"cppRustHashEqual": 0, "cppGoHashEqual": 0, "cppRustQualityEqual": 0, "cppGoQualityEqual": 0,
                "refHashEqualCpp": 0, "refQualityEqualCpp": 0})
mism = []
with open(OUT, "w") as out:
    for iid, data, rgb, ref, recsha in inputs():
        r = run(rgb)
        rec = {"id": iid, "w": int(rgb.shape[1]), "h": int(rgb.shape[0]), **r, "ref": ref}
        if CPP:
            for k in ("rust", "go"):
                tot["cpp%sQualityEqual" % k.capitalize()] += r["cpp"]["quality"] == r[k]["quality"]
                for nm in NAMES:
                    a, b = r["cpp"]["hashes"][nm], r[k]["hashes"][nm]
                    if a == b:
                        tot["cpp%sHashEqual" % k.capitalize()] += 1
                    else:
                        mism.append({"id": iid, "variant": nm, "pair": "cpp-" + k, "bits": hd(a, b), "qualityCpp": r["cpp"]["quality"], "quality": r[k]["quality"]})
        tot["inputs"] += 1
        if recsha is not None:
            tot["bytesSha256Compared"] += 1
            tot["bytesSha256EqualRecorded"] += hashlib.sha256(data).hexdigest() == recsha
        tot["rustGoQualityEqual"] += r["rust"]["quality"] == r["go"]["quality"]
        for nm in NAMES:
            a, b = r["rust"]["hashes"][nm], r["go"]["hashes"][nm]
            tot["rustGoHashCompared"] += 1
            if a == b:
                tot["rustGoHashEqual"] += 1
            else:
                mism.append({"id": iid, "variant": nm, "pair": "rust-go", "bits": hd(a, b), "qualityRust": r["rust"]["quality"], "qualityGo": r["go"]["quality"]})
        if ref["quality"] is not None:
            tot["refQualityCompared"] += 1
            tot["refQualityEqualRust"] += r["rust"]["quality"] == ref["quality"]
            tot["refQualityEqualGo"] += r["go"]["quality"] == ref["quality"]
            if CPP:
                tot["refQualityEqualCpp"] += r["cpp"]["quality"] == ref["quality"]
        if ref["hashes"]:
            for nm, hx in ref["hashes"].items():
                tot["refHashCompared"] += 1
                for k in ("rust", "go") + (("cpp",) if CPP else ()):
                    if r[k]["hashes"][nm] == hx:
                        tot["refHashEqual" + k.capitalize()] += 1
                    else:
                        mism.append({"id": iid, "variant": nm, "pair": k + "-ref", "bits": hd(r[k]["hashes"][nm], hx), "quality": r[k]["quality"], "refQuality": ref["quality"]})
        out.write(json.dumps(rec, sort_keys=True) + "\n")
for p in procs.values():
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("bridge exit nonzero")
print(json.dumps({"mode": mode, "elapsedSeconds": round(time.time() - t0, 1), "totals": tot, "mismatches": mism}, indent=1))
