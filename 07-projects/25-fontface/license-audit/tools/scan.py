import sys, os, json
from fontTools.ttLib import TTFont, TTCollection
root = sys.argv[1]; out = []
def best(name, nid):
    vals = [r.toUnicode().strip() for r in name.names if r.nameID == nid and _ok(r)]
    return vals
def _ok(r):
    try: r.toUnicode(); return True
    except Exception: return False
for dp, _, fs in os.walk(root):
    for fn in fs:
        p = os.path.join(dp, fn); rel = os.path.relpath(p, root).replace("\\", "/")
        rec = {"path": rel}
        try:
            fonts = TTCollection(p, lazy=True).fonts if fn.lower().endswith(".ttc") else [TTFont(p, lazy=True, fontNumber=0)]
            f = fonts[0]
            if "name" not in f: rec["issue"] = "no name table"
            else:
                n = f["name"]
                fam = [v for v in best(n, 1) if v]; sub = [v for v in best(n, 2) if v]
                rec.update(family=fam[:1], typo=[v for v in best(n,16) if v][:1], full=[v for v in best(n,4) if v][:1], ps=[v for v in best(n,6) if v][:1], sub=sub[:1])
                miss = [r.platformID for r in n.names if r.nameID == 1 and not (r.toUnicode().strip() if _ok(r) else "")]
                if not fam: rec["issue"] = "empty family (nameID 1)"
                elif miss: rec["issue"] = f"empty family on platform(s) {sorted(set(miss))}"
                elif not [v for v in best(n,4) if v]: rec["issue"] = "empty full name"
        except Exception as e:
            rec["issue"] = f"unreadable: {type(e).__name__}: {e}"[:200]
        out.append(rec)
json.dump(out, open(sys.argv[2], "w"), indent=0)
bad = [r for r in out if "issue" in r]
print(len(out), "scanned;", len(bad), "with issues")
for r in bad: print(r)
