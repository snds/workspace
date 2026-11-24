import collections, csv, glob, hashlib, json, os, re, sys
from fontTools.ttLib import TTFont
sys.stdout.reconfigure(encoding="utf-8")
def info(p):
    try:
        f = TTFont(p, lazy=True); n = f["name"]
        return n.getDebugName(6) or "", (n.getDebugName(5) or "").strip(), n.getDebugName(1) or "", f.flavor or ("otf" if f.sfntVersion == "OTTO" else "ttf")
    except Exception as e:
        return "", "unreadable", "", ""
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
FONT = re.compile(r"\.(otf|ttf|woff2?)$", re.I)
# fresh downloads
dl = []
for p in glob.glob("ydl/**/*", recursive=True):
    if FONT.search(p):
        ps, ver, fam, fl = info(p)
        kit = os.path.relpath(p, "ydl").split(os.sep)[0]
        kind = "web" if "webfont" in kit or fl in ("woff", "woff2") else "desktop"
        dl.append(dict(src=kit, file=os.path.basename(p), ps=ps, ver=ver, fam=fam, fmt=fl, kind=kind, md5=md5(p)))
# library
a = json.load(open("audit3.json", encoding="utf-8"))
lib = collections.defaultdict(list)
for r in a["records"]:
    if not r.get("n6"): continue
    lp = os.path.join("all", r["path"])
    if not os.path.exists(lp): continue
    _, ver, _, fl = info(lp)
    lib[r["n6"]].append(dict(path=r["path"], ver=ver, md5=r.get("md5"), fmt=fl))
# drive zips (extracted earlier)
dz = collections.defaultdict(list)
for p in glob.glob("yx/**/*", recursive=True):
    if FONT.search(p):
        ps, ver, _, fl = info(p)
        src = open(os.path.join("yx", os.path.relpath(p, "yx").split(os.sep)[0], "_source.txt"), encoding="utf-8").read().strip()
        dz[ps].append(dict(src=src, ver=ver, md5=md5(p), fmt=fl))
rows = []
for d in dl:
    L = [x for x in lib.get(d["ps"], []) if x["fmt"] == d["fmt"]] or lib.get(d["ps"], [])
    Z = [x for x in dz.get(d["ps"], []) if x["fmt"] == d["fmt"]]
    if any(x["md5"] == d["md5"] for x in L): ls = "identical"
    elif L: ls = "different version" if any(x["ver"] != d["ver"] for x in L) else "different bytes, same version"
    else: ls = "missing"
    zs = "identical" if any(x["md5"] == d["md5"] for x in Z) else ("different" if Z else "none")
    rows.append(dict(d, library=ls, library_paths=" | ".join(x["path"] + " [" + x["ver"] + "]" for x in L[:3]), drive_zip=zs))
with open("ywft-compare.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
fam = collections.defaultdict(collections.Counter)
for r in rows: fam[(r["src"], r["kind"])][r["library"]] += 1
for (s, k), c in sorted(fam.items()): print(f"{s[:46]:<46} {k:<7} {dict(c)}")
print("drive zip vs download (desktop):", collections.Counter(r["drive_zip"] for r in rows if r["kind"] == "desktop"))
