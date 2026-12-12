import hashlib, json, os, sys
ref = json.load(open(sys.argv[1])); data = sys.argv[2]; tree = json.load(open(sys.argv[3]))
tmap = {e["path"]: e["sha"] for e in tree["tree"]}
print({k: v for k, v in ref.items() if k != "files"} if len(str({k: v for k, v in ref.items() if k != "files"})) < 800 else list(ref))
print(ref["files"][0])
ok = 0
for f in ref["files"]:
    b = open(os.path.join(data, f["path"]), "rb").read()
    s1 = hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
    keys = [k for k in f if "sha1" in k.lower() or "blob" in k.lower()]
    pin1 = f[keys[0]] if keys else None
    up = [p for p in tmap if p.endswith("pdq/data/" + f["path"]) or p == "pdq/data/" + f["path"]]
    good = hashlib.sha256(b).hexdigest() == f["sha256"] and s1 == pin1 and up and tmap[up[0]] == s1
    ok += bool(good)
    if not good: print("BAD", f["path"], up)
print(f"{ok}/{len(ref['files'])}")
