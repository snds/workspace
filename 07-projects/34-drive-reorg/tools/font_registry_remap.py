"""Point the font license registry at today's paths, matching rows by Drive file ID (IDs survive moves).

license-by-file rows get their current path (relative to 05-Fonts) and a `status` column:
  library  - in 05-Fonts;  staged - moved to 99-Review by the reorg (path kept as the 99-Review path);
  missing  - ID no longer found (left on its old path).
license-registry is re-aggregated per family folder from library rows with build_registry.py's own logic.
Writes <out>/license-by-file.csv and <out>/license-registry.csv; never touches the originals.

Usage:
    python -I tools/font_registry_remap.py font-audit assess/fonts-listing-3.json assess/rev-*.json <out-dir>
"""
import collections
import csv
import json
import os
import sys

RANK = {"confirmed": 0, "strong": 1, "inferred": 2, "unknown": 3}


def main(audit, listing, *rest):
    *revs, out = rest
    where = {x["ID"]: ("library", x["Path"]) for x in json.load(open(listing, encoding="utf-8"))}
    for r in revs:
        for x in json.load(open(r, encoding="utf-8")):
            where.setdefault(x["ID"], ("staged", x["Path"]))
    rows = list(csv.DictReader(open(os.path.join(audit, "license-by-file.csv"), encoding="utf-8")))
    stat = collections.Counter()
    for r in rows:
        st, p = where.get(r["file_id"], ("missing", r["path"]))
        stat[st, p != r["path"]] += 1
        r["path"], r["status"] = p, st
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "license-by-file.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    fam = collections.defaultdict(list)
    for r in rows:
        if r["status"] == "library" and "/" in r["path"]:
            fam[r["path"].split("/")[0]].append(r)
    reg = []
    for top, rs in sorted(fam.items(), key=lambda kv: kv[0].lower()):
        types = collections.Counter(r["license_type"] for r in rs)
        best = min(rs, key=lambda r: RANK[r["confidence"]])
        srcs = sorted({s for r in rs for s in r["sources"].split(" | ") if s.startswith(("Drive:", "Gmail:"))})
        reg.append({"family_folder": top, "files": len(rs), "license_type": types.most_common(1)[0][0],
                    "mixed_types": "; ".join(f"{k} ({v})" for k, v in types.most_common()[1:]),
                    "confidence": best["confidence"], "foundry": next((r["foundry"] for r in rs if r["foundry"]), ""),
                    "license_url": next((r["license_url"] for r in rs if r["license_url"]), ""),
                    "evidence": " | ".join(srcs) or best["sources"],
                    "flags": ", ".join(sorted({f for r in rs for f in r["flags"].split(", ") if f})),
                    "license_docs_in_folder": " | ".join(sorted({d for r in rs for d in r["license_docs_in_folder"].split(" | ") if d}))})
    with open(os.path.join(out, "license-registry.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(reg[0].keys()))
        w.writeheader()
        w.writerows(reg)
    print(f"{len(rows)} file rows: " + ", ".join(f"{s}{' (path changed)' if c else ''} {n}" for (s, c), n in sorted(stat.items())))
    print(f"{len(reg)} family folders in the registry")


if __name__ == "__main__":
    main(*sys.argv[1:])
