import csv, json, sys, collections, re
P, out = sys.argv[1], sys.argv[2]
reg = list(csv.DictReader(open(P + "/license-registry.csv", encoding="utf-8")))
files = list(csv.DictReader(open(P + "/license-by-file.csv", encoding="utf-8")))
GROUP = [("Purchased", r"purchased"), ("Open source", r"OFL|Apache|Ubuntu|GPL|Creative Commons|Public domain"),
         ("Free license", r"^Free|Freeware"), ("Personal use only", r"Personal"), ("Trial / demo", r"Trial"), ("Web only", r"^Web only"),
         ("Restricted", r"Restricted"), ("Commercial, unverified", r"^Commercial \("), ("Unknown", r"Unknown")]
def group(t): return next(g for g, rx in GROUP if re.search(rx, t))
types = sorted({r["license_type"] for r in files} | {r["license_type"] for r in reg})
T = {t: i for i, t in enumerate(types)}
CONF = ["confirmed", "strong", "inferred", "unknown"]
FL = sorted({f for r in files for f in r["flags"].split(", ") if f})
by = collections.defaultdict(list)
for r in files: by[r["path"].split("/")[0]].append(r)
fams = []
for g in reg:
    rs = by[g["family_folder"]]
    cp = next((r["copyright"] for r in rs if r["copyright"]), "")
    fams.append({
        "n": g["family_folder"], "t": T[g["license_type"]], "c": CONF.index(g["confidence"]),
        "fo": g["foundry"], "u": g["license_url"], "e": g["evidence"], "cp": cp,
        "d": [d for d in g["license_docs_in_folder"].split(" | ") if d],
        "fl": [FL.index(f) for f in g["flags"].split(", ") if f],
        "fam": sorted({r["family"] for r in rs if r["family"]})[:6],
        "f": [[r["path"].split("/", 1)[1] if "/" in r["path"] else r["path"], r["postscript_name"], T[r["license_type"]],
               CONF.index(r["confidence"]), [FL.index(f) for f in r["flags"].split(", ") if f], r["file_id"],
               r["embedding"], r["sources"] if r["sources"] != g["evidence"] else ""] for r in rs],
    })
data = {"types": types, "groups": [group(t) for t in types], "groupOrder": [g for g, _ in GROUP], "conf": CONF, "flags": FL,
        "fams": fams, "generated": "2026-10-13"}
json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(fams), "families", len(files), "files", len(types), "types", FL)
