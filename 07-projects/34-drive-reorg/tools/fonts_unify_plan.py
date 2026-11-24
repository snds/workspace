"""Plan folding FontBase/Full Font List, Full Font List and 04-Resources/YWFT into the 05-Fonts family tree. Read-only.

Library index = every font under 05-Fonts outside the sources: MD5, PostScript names (license registry with
today's path changes applied) and family -> folder. Per source font:
  identical MD5 in library or earlier source file  -> 99-Review/Duplicates/<orig path>
  same PostScript name already in library          -> 99-Review/Superseded-Versions/<orig path>
                                                      (the library copy is the one the Oct 2026 font session repaired)
  otherwise -> <family folder>/desktop|web/<name>   (existing folder by PS name or family, else a new one;
                                                      clash with a different file -> <sub>/other-versions/<src>/)
YWFT webfont kits move whole to <Family>/web/<kit>. Archives go to the family they hold (extraction separate).
Typeface/FontBase manager backups -> 05-Fonts/Font Manager Backups/ (00-Licensing is reserved, never written).

Usage:
    .venv/Scripts/python -I tools/fonts_unify_plan.py <local-ffl-dir> assess
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from fonts_family_plan import FONT, WEB, strip_style  # noqa: E402
from fonts_sort import family_of, norm  # noqa: E402

F = "04-Creative/05-Fonts"
SRC = ("FontBase/", "Full Font List/")
KITS = {"Ardela Edge Webfont": "Ardela Edge", "BB Strata Pro Webfont": "BB Strata Pro ML",
        "Manifold CF Webfont": "Manifold CF", "Manifold Extended CF Webfont": "Manifold Extended CF",
        "Apex Webfont": "Apex", "Rouben Webfont": "Rouben", "Inndam Webfont": "Inndam", "MBF Atom Webfont": "MBF Atom"}
ARCH = {"FontBase/Full Font List/Museo-all5.rar": "Museo", "FontBase/Full Font List/PFDinDisplayPro.rar": "PF DinDisplay Pro",
        "FontBase/Full Font List/Lakrits.rar": "../../11-Tech/Apps/Windows Themes", "Full Font List/Normative Pro Family.zip": "Normative Pro"}


def main(local, out):
    xs = json.load(open(os.path.join(out, "fonts-listing-2.json"), encoding="utf-8"))
    md5 = lambda x: (x.get("Hashes") or {}).get("md5")  # noqa: E731
    lib = [x for x in xs if not x["IsDir"] and not x["Path"].startswith(SRC + ("00-Licensing/",)) and "/" in x["Path"]]
    lib_md5 = {md5(x): x["Path"] for x in lib if md5(x)}
    tops = {x["Path"] for x in xs if x["IsDir"] and "/" not in x["Path"]}
    moved = {r["old_path"][len(F) + 1:]: r["new_path"][len(F) + 1:]
             for r in csv.DictReader(open("font-audit/path-changes-2026-10-17.csv", encoding="utf-8"))}
    live = {x["Path"] for x in lib}
    ps_folder, fam_folder = {}, defaultdict(Counter)
    for r in csv.DictReader(open("font-audit/license-by-file.csv", encoding="utf-8")):
        p = moved.get(r["path"], r["path"])
        if p not in live:
            continue
        top = p.split("/")[0]
        if r["postscript_name"].strip():
            ps_folder[r["postscript_name"].strip().casefold()] = (top, p)
        if r["family"].strip():
            fam_folder[norm(strip_style(r["family"]))][top] += 1
    for t in tops:
        fam_folder[norm(t)][t] += 1000  # a folder named after the family wins
    taken = {x["Path"].lower(): md5(x) for x in xs}
    plan, seen, new_fams = [], {}, Counter()

    def add(src, dst, id_, why, kind="file"):
        plan.append({"src": f"{F}/{src}" if not src.startswith("04-") else src, "dst": dst, "id": id_, "kind": kind, "reason": why})

    for x in sorted((x for x in xs if not x["IsDir"] and x["Path"].startswith(SRC)), key=lambda x: x["Path"]):
        p, ext = x["Path"], os.path.splitext(x["Name"])[1].lower()
        if p in ARCH:
            d = os.path.normpath(f"{F}/{ARCH[p]}/{x['Name']}").replace(os.sep, "/")
            add(p, d, x["ID"], "font archive kept with its family" if d.startswith(F) else "Windows theme (bundles fonts)")
            continue
        if ext not in FONT:
            sub = "Typeface" if ext == ".typeface-backup" else "FontBase"
            add(p, f"{F}/Font Manager Backups/{sub}/{x['Name']}", x["ID"], "font-manager backup/config")
            continue
        if md5(x) in lib_md5 or md5(x) in seen:
            add(p, f"99-Review/Duplicates/{F}/{p}", x["ID"], f"identical to {lib_md5.get(md5(x)) or seen[md5(x)]}")
            continue
        seen[md5(x)] = p
        fam, ps = family_of(os.path.join(local, p))
        if ps.casefold() in ps_folder:
            add(p, f"99-Review/Superseded-Versions/{F}/{p}", x["ID"], f"same PostScript name {ps} as repaired {ps_folder[ps.casefold()][1]}")
            continue
        fam = strip_style(fam.strip() or os.path.splitext(x["Name"])[0])
        cands = fam_folder.get(norm(fam))
        folder = cands.most_common(1)[0][0] if cands else re.sub(r'[<>:"/\\|?*]', "", fam).strip()
        if not cands:
            new_fams[folder] += 1
            fam_folder[norm(fam)][folder] += 1000
        sub = "web" if ext in WEB else "desktop"
        dst = f"{folder}/{sub}/{x['Name']}"
        if dst.lower() in taken:
            dst = f"{folder}/{sub}/other-versions/{p.split('/')[-2]}/{x['Name']}"
        taken[dst.lower()] = md5(x)
        if ps:
            ps_folder[ps.casefold()] = (folder, dst)
        add(p, f"{F}/{dst}", x["ID"], f"family {folder}")
    # top-level loose files of 05-Fonts
    for x in xs:
        if x["Path"] == "export-26-05-10-175600.typeface-backup":
            add(x["Path"], f"{F}/Font Manager Backups/Typeface/{x['Name']}", x["ID"], "font-manager backup")
        if x["Path"] == "berkeley-mono-typeface.zip":
            add(x["Path"], f"{F}/berkeley-mono/{x['Name']}", x["ID"], "vendor zip kept with its family")
    y = json.load(open(os.path.join(out, "ywft-listing.json"), encoding="utf-8"))
    for x in y:
        if x["IsDir"] and x["Path"].count("/") == 1 and x["Name"] in KITS:
            add(f"04-Creative/04-Resources/YWFT/{x['Path']}", f"{F}/{KITS[x['Name']]}/web/{x['Name']}", x["ID"],
                "YWFT webfont kit (kept whole)", kind="folder")
    w = csv.DictWriter(open(os.path.join(out, "fonts-unify-plan.csv"), "w", newline="", encoding="utf-8"),
                       fieldnames=["src", "dst", "id", "kind", "reason"])
    w.writeheader()
    w.writerows(plan)
    c = Counter("dup" if r["dst"].startswith("99-Review/Dup") else "superseded" if r["dst"].startswith("99-Review/Sup")
                else "kit" if r["kind"] == "folder" else "other-version" if "/other-versions/" in r["dst"] else "library"
                for r in plan)
    print(len(plan), dict(c), "| new family folders", len(new_fams))
    print(new_fams.most_common(25))


if __name__ == "__main__":
    main(*sys.argv[1:3])
