"""Recheck visited walk repositories against public GitHub metadata (read-only GETs, licence blobs in memory only)."""
import base64, hashlib, json, re, subprocess, sys
sys.path.insert(0, sys.argv[1])
import verify_manifest as vm
M = json.load(open(sys.argv[2]))
OUT = sys.argv[3]
LIC = re.compile(r"^(licen[cs]e|copying|unlicense)([-._][a-z0-9.-]+)?$", re.I)

def api(path):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if r.returncode:
        return {"_error": r.stderr.strip()[:200]}
    return json.loads(r.stdout)

TS_DIRS = {"node_modules","vendor","testdata","third_party","third-party","examples","example","test","tests","__tests__","__mocks__","fixtures","dist","build"}
PY_DIRS = {"vendor","vendored","_vendor","testdata","third_party","third-party","examples","example","test","tests","node_modules","site-packages","__pycache__","venv","build","dist"}

def eligible(lang, path):
    parts = path.split("/"); name = parts[-1]; dirs = parts[:-1]
    if lang == "TypeScript":
        if not re.search(r"\.(ts|mts|cts)$", name): return False
        if re.search(r"\.d\.(ts|mts|cts)$", name) or re.search(r"\.d\.[^/]*\.ts$", name): return False
        if re.search(r"\.(test|spec)\.(ts|mts|cts)$", name): return False
        if name.startswith("."): return False
        return not any(d in TS_DIRS or d.startswith(".") for d in dirs)
    if not re.search(r"\.(py|pyw)$", name): return False
    if name in ("setup.py","conftest.py") or name.startswith("test_") or name.startswith("."): return False
    if re.search(r"(_test|_pb2|_pb2_grpc)\.py$", name): return False
    return not any(d in PY_DIRS or d.startswith(".") for d in dirs)

res = {}
for lang in ("TypeScript","Python"):
    for w in M["walks"][lang]:
        f = w.get("facts")
        if not f: continue
        full = w["fullName"]; sha = f["revision"]
        r = {"lang": lang, "verdict": w["verdict"], "reason": w.get("reason")}
        repo = api(f"repos/{full}")
        r["repo"] = {k: repo.get(k) for k in ("full_name","fork","archived","size","created_at","default_branch","language")}
        r["repo"]["parent"] = (repo.get("parent") or {}).get("full_name")
        c = api(f"repos/{full}/git/commits/{sha}")
        r["commitExists"] = c.get("sha") == sha
        r["commitDate"] = (c.get("committer") or {}).get("date")
        cmp_ = api(f"repos/{full}/compare/{sha}...{repo.get('default_branch')}")
        r["ancestorOfBranch"] = cmp_.get("status"); r["aheadBy"] = cmp_.get("ahead_by")
        t = api(f"repos/{full}/git/trees/{sha}?recursive=1")
        r["truncated"] = t.get("truncated")
        n = b = over = sym = sub = zero = 0
        for e in t.get("tree", []):
            if e["type"] == "commit": sub += 1; continue
            if e["type"] != "blob": continue
            if not eligible(lang, e["path"]): continue
            if e["mode"] == "120000": sym += 1; continue
            if e["size"] > 1048576: over += 1; continue
            n += 1; b += e["size"]; zero += e["size"] == 0
        r["count"] = {"eligiblePathCount": n, "eligiblePathBytes": b, "oversizePathCount": over, "symlinkCount": sym, "submoduleCount": sub, "zeroByte": zero}
        lic = []
        for e in t.get("tree", []):
            if "/" not in e["path"] and e["type"] == "blob" and LIC.match(e["path"]):
                bl = api(f"repos/{full}/git/blobs/{e['sha']}")
                data = base64.b64decode(bl.get("content", ""))
                lic.append({"path": e["path"], "gitBlobSha1": e["sha"], "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "spdx": vm.classify(data)})
        r["licence"] = sorted(lic, key=lambda x: x["path"])
        res[full] = r
        print(full, r["commitExists"], r["ancestorOfBranch"], r["count"]["eligiblePathCount"], [x["spdx"] for x in lic], file=sys.stderr)
json.dump(res, open(OUT, "w"), indent=1)
