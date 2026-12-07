import hashlib, json, os, sys, urllib.request
acq, dest = sys.argv[1], sys.argv[2]
a = json.load(open(acq)); c = a["commit"]
def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "pdq-recheck"})
    return urllib.request.urlopen(req, timeout=60).read()
commit = json.loads(get(f"https://api.github.com/repos/meta/ThreatExchange/git/commits/{c}"))
print("commit sha", commit["sha"], "tree", commit["tree"]["sha"])
tb = get(a["treeUrl"]); open(os.path.join(dest, "..", "tree.json"), "wb").write(tb)
tree = json.loads(tb); print("tree sha256", hashlib.sha256(tb).hexdigest(), "recorded", a["treeSha256"], "truncated", tree["truncated"], "treesha", tree["sha"])
tmap = {e["path"]: e["sha"] for e in tree["tree"]}
ok = 0
for f in a["files"]:
    b = get(f["url"]); assert f["url"] == f"https://raw.githubusercontent.com/meta/ThreatExchange/{c}/{f['path']}"
    p = os.path.join(dest, f["path"]); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(b)
    s256 = hashlib.sha256(b).hexdigest(); s1 = hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
    good = s256 == f["sha256"] and s1 == f["gitBlobSha1"] and len(b) == f["bytes"] and tmap.get(f["path"]) == s1
    ok += good; print("OK " if good else "BAD", f["path"], len(b), s256)
print(f"{ok}/{len(a['files'])} match")
