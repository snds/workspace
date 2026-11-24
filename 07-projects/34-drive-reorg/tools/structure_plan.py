"""Plan structural cleanup (read-only): stage empty folders, flatten same-name wrapper folders, group .app bundles.

Exclusions everywhere: 99-Review, 05-Projects (code repos), 10-Gaming (game installs), 11-Tech/Apps software
trees (except moving whole .app bundles), the Facebook export, and anything inside a package folder
(.app .key .bundle .boxer .xcarchive .pages .numbers) or an InDesign Links / Document fonts folder.

Writes assess/structure-empty.csv (folder-if-empty moves), assess/structure-flatten.csv (file/folder moves of
the inner wrapper's children up one level, then the emptied inner folder), assess/structure-apps.csv.

Usage:
    python -I tools/structure_plan.py assess/drive.json
"""
import csv
import json
import os
import re
import sys
from collections import defaultdict

PKG = re.compile(r"\.(app|key|bundle|boxer|xcarchive|pages|numbers|lproj|framework)(/|$)|(^|/)(Links|Document fonts)(/|$)", re.I)
SKIP = ("99-Review/", "05-Projects/", "10-Gaming/", "01-Documents/07-Personal/facebook-SNDS117-002")


def excluded(p, apps_ok=False):
    if p.startswith(SKIP) or PKG.search(p):
        return True
    return p.startswith("11-Tech/Apps/") and not apps_ok


def main(listing):
    xs = json.load(open(listing, encoding="utf-8"))
    byp = {x["Path"]: x for x in xs}
    kids = defaultdict(list)
    for x in xs:
        kids[os.path.dirname(x["Path"])].append(x)
    dirs = [x["Path"] for x in xs if x["IsDir"]]
    nonempty = set()
    for x in xs:
        if not x["IsDir"]:
            p = os.path.dirname(x["Path"])
            while p and p not in nonempty:
                nonempty.add(p)
                p = os.path.dirname(p)
    empty = {d for d in dirs if d not in nonempty}
    top = sorted(d for d in empty if os.path.dirname(d) not in empty and not excluded(d))
    rows = [{"src": d, "dst": f"99-Review/Empty-or-Junk/{d}", "id": byp[d]["ID"], "kind": "folder-if-empty",
             "reason": "empty folder"} for d in top]
    w = csv.DictWriter(open("assess/structure-empty.csv", "w", newline="", encoding="utf-8"),
                       fieldnames=["src", "dst", "id", "kind", "reason"])
    w.writeheader()
    w.writerows(rows)
    # wrappers: outer/X/X where outer X holds only the inner X
    flat, inner_empty = [], []
    for d in dirs:
        k = kids[d]
        if len(k) == 1 and k[0]["IsDir"] and k[0]["Name"].casefold() == os.path.basename(d).casefold() \
                and not excluded(d) and d not in empty:
            inner = k[0]["Path"]
            names = {c["Name"].casefold() for c in kids[inner]}
            if os.path.basename(d).casefold() in names:
                continue  # a child shares the wrapper's name; flattening would collide
            for c in kids[inner]:
                flat.append({"src": c["Path"], "dst": f"{d}/{c['Name']}", "id": c["ID"],
                             "kind": "folder" if c["IsDir"] else "file", "reason": f"flatten wrapper {inner}"})
            inner_empty.append({"src": inner, "dst": f"99-Review/Empty-or-Junk/{inner}", "id": byp[inner]["ID"],
                                "kind": "folder-if-empty", "reason": "emptied wrapper folder"})
    w = csv.DictWriter(open("assess/structure-flatten.csv", "w", newline="", encoding="utf-8"),
                       fieldnames=["src", "dst", "id", "kind", "reason"])
    w.writeheader()
    w.writerows(flat + inner_empty)
    apps = [x for x in xs if x["IsDir"] and x["Name"].lower().endswith(".app") and not x["Path"].startswith("99-Review/")
            and not re.search(r"\.app/", x["Path"], re.I)]
    arows = [{"src": a["Path"], "dst": f"11-Tech/Apps/Mac/{a['Name']}", "id": a["ID"], "kind": "folder",
              "reason": "group macOS .app bundles (kept as-is)"} for a in apps if os.path.dirname(a["Path"]) != "11-Tech/Apps/Mac"]
    w = csv.DictWriter(open("assess/structure-apps.csv", "w", newline="", encoding="utf-8"),
                       fieldnames=["src", "dst", "id", "kind", "reason"])
    w.writeheader()
    w.writerows(arows)
    print(f"empty (topmost, after exclusions): {len(rows)} | wrappers flattened: {len(inner_empty)} "
          f"({len(flat)} child moves) | .app bundles to group: {len(arows)}")
    for a in arows:
        print("   app:", a["src"])
    for r in inner_empty[:12]:
        print("   wrap:", r["src"])


if __name__ == "__main__":
    main(*sys.argv[1:2])
