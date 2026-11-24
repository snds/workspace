"""Find fonts packaged with InDesign projects ("Document fonts" folders) that the 05-Fonts library lacks. Read-only.

A packaged font is "in the library" when its MD5 matches a library file or its PostScript name matches a library
font (registry rows + library .pfb files read locally). Missing fonts are deduped by PostScript name (best copy:
.otf > .ttf > .pfb, then largest); a .pfb brings its matching .pfm. Each goes to an existing family folder (by
family name) or a new one: <family>/desktop/<name>, clash -> desktop/other-versions/<package>/<name>.

Writes assess/indd-fonts-report.csv (every packaged font + verdict) and assess/indd-fonts-copy.csv (src,dst,id).

Usage:
    .venv/Scripts/python -I tools/fonts_indd_check.py <local packaged fonts> <local library pfb> assess
"""
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from fonts_family_plan import strip_style  # noqa: E402
from fonts_sort import family_of, norm  # noqa: E402

F = "04-Creative/05-Fonts"
FX = (".otf", ".ttf", ".ttc", ".pfb", ".pfm")
PREF = {".otf": 0, ".ttf": 1, ".ttc": 2, ".pfb": 3, ".pfm": 4}


def main(pk_dir, t1_dir, out):
    lib = json.load(open(os.path.join(out, "fonts-listing-4.json"), encoding="utf-8"))
    lib_md5 = {(x.get("Hashes") or {}).get("md5") for x in lib}
    lib_md5.discard(None)
    ps_lib, fam_folder = set(), defaultdict(Counter)
    for r in csv.DictReader(open("font-audit/2026-10-17/license-by-file.csv", encoding="utf-8")):
        if r["status"] == "library" and "/" in r["path"]:
            ps_lib.add(r["postscript_name"].strip().casefold())
            if r["family"].strip():
                fam_folder[norm(strip_style(r["family"]))][r["path"].split("/")[0]] += 1
    for root, _, fs in os.walk(t1_dir):
        for f in fs:
            fam, ps = family_of(os.path.join(root, f))
            ps_lib.add(ps.casefold())
            if fam:
                fam_folder[norm(strip_style(fam))][os.path.relpath(root, t1_dir).split(os.sep)[0]] += 1
    tops = {x["Path"].split("/")[0] for x in lib if "/" in x["Path"]}
    for t in tops:
        fam_folder[norm(t)][t] += 1000
    ps_lib.discard("")
    taken = {x["Path"].lower() for x in lib}
    pk = [x for x in json.load(open(os.path.join(out, "indd-listing.json"), encoding="utf-8"))
          if re.search(r"/document fonts/", x["Path"], re.I)]
    pk += [x for x in json.load(open(os.path.join(out, "drive.json"), encoding="utf-8"))
           if not x["IsDir"] and x["Path"].startswith("04-Creative/02-Work/Critical Mass/Moen/Moen Redesign/Styleguides/Site-Wide/Fonts/")]
    report, missing = [], defaultdict(list)
    for x in pk:
        ext = os.path.splitext(x["Name"])[1].lower()
        loc = os.path.join(pk_dir, x["Path"])
        if ext not in FX:
            why = "Mac suitcase/LWFN (resource fork not kept on Drive)" if ext == "" else "not a font (" + ext + ")"
            report.append((x["Path"], "", "", why))
            continue
        fam, ps = family_of(loc) if os.path.exists(loc) else ("", "")
        md5 = (x.get("Hashes") or {}).get("md5")
        if md5 in lib_md5:
            v = "in library (identical file)"
        elif ps and ps.casefold() in ps_lib:
            v = "in library (same PostScript name)"
        elif not ps:
            v = "unreadable font file"
        else:
            v = "MISSING"
            missing[ps.casefold()].append((x, fam, ps, ext))
        report.append((x["Path"], ps, fam, v))
    plan = []
    for key, cands in missing.items():
        fonts = [c for c in cands if c[3] != ".pfm"]
        pfms = [c for c in cands if c[3] == ".pfm"]
        best = min(fonts or cands, key=lambda c: (PREF[c[3]], -c[0]["Size"]))
        pick = [best] + ([max(pfms, key=lambda c: c[0]["Size"])] if best[3] == ".pfb" and pfms else [])
        fam = strip_style(best[1] or best[2].split("-")[0])
        c = fam_folder.get(norm(fam))
        folder = c.most_common(1)[0][0] if c else re.sub(r'[<>:"/\\|?*]', "", fam).strip()
        if not c:
            fam_folder[norm(fam)][folder] += 1000
        for x, _, ps, _ in pick:
            dst = f"{folder}/desktop/{x['Name']}"
            if dst.lower() in taken:
                pkg = re.split(r"/document fonts/", x["Path"], flags=re.I)[0].split("/")[-1]
                dst = f"{folder}/desktop/other-versions/{pkg}/{x['Name']}"
            taken.add(dst.lower())
            plan.append({"src": x["Path"], "dst": f"{F}/{dst}", "id": x["ID"], "kind": "copy",
                         "reason": f"packaged font {ps} not in library"})
    with open(os.path.join(out, "indd-fonts-report.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["packaged_path", "postscript_name", "family", "verdict"])
        w.writerows(sorted(report))
    with open(os.path.join(out, "indd-fonts-copy.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["src", "dst", "id", "kind", "reason"])
        w.writeheader()
        w.writerows(plan)
    print(Counter(r[3] for r in report).most_common())
    print(f"missing PostScript names {len(missing)} -> {len(plan)} files to copy")
    for p in plan:
        print("  ", p["dst"][len(F) + 1:], "<-", p["src"].split("/")[2], "|", p["reason"].split()[2])


if __name__ == "__main__":
    main(*sys.argv[1:4])
