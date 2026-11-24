"""Add library fonts that have no registry row, using the font session's own pipeline (2026-10-17).

1. pick: 05-Fonts files not in the registry by file ID with a registry extension (.otf .ttf .ttc .woff .woff2),
   plus .dfont (one row per face) and fonts copied in from InDesign packages (incl. Type 1 .pfb; .pfm is metrics).
2. scan the local copies into audit.py-style records (name IDs 0/1/6/13/14, fsType).
3. tools/font_fix/license_inventory.py -> tools/font_fix/build_registry.py on just those rows (same rules,
   Drive/Gmail/account evidence), into <work>/.
4. merge with the current registry (font-audit/2026-10-17), re-aggregate per family folder, rebuild the
   Typeface License tags from all rows, write <out>/ (new files; nothing existing is overwritten).

Usage:
    .venv/Scripts/python -I tools/font_registry_add.py pick <listing.json> <ids.txt>
    .venv/Scripts/python -I tools/font_registry_add.py build <listing.json> <local dir> <work> <out>
"""
import collections
import csv
import json
import os
import re
import subprocess
import sys

from fontTools.misc.macRes import ResourceReader
from fontTools.t1Lib import T1Font
from fontTools.ttLib import TTCollection, TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
REG = "font-audit/2026-10-17/license-by-file.csv"
FX = (".otf", ".ttf", ".ttc", ".woff", ".woff2", ".dfont")


def nm(n, i):
    for key in ((3, 1, 0x409), (3, 10, 0x409), (1, 0, 0)):
        r = n.getName(i, *key)
        if r:
            try:
                return r.toUnicode()
            except Exception:  # noqa: BLE001
                return None
    return None


def lib_files(listing):
    return [x for x in json.load(open(listing, encoding="utf-8")) if not x["Path"].startswith("00-Licensing/")]


def pick(listing, ids_out):
    reg = {r["file_id"] for r in csv.DictReader(open(REG, encoding="utf-8"))}
    indd = {r["dst_id"] for r in csv.DictReader(open("assess/indd-fonts-copy-results.csv", encoding="utf-8"))}
    new = [x for x in lib_files(listing) if x["ID"] not in reg
           and (x["Name"].lower().endswith(FX) or (x["ID"] in indd and not x["Name"].lower().endswith(".pfm")))]
    open(ids_out, "w", encoding="utf-8").write("\n".join(x["Path"] for x in new) + "\n")
    print(len(new), "files")


def record(path, fid, f):
    n = f["name"]
    rec = {"path": path, "id": fid, **{f"n{i}": nm(n, i) for i in (0, 1, 2, 6, 13, 14, 16)}}
    if "OS/2" in f:
        rec["fsType"] = f["OS/2"].fsType
    return rec


def build(listing, local, work, out):
    files = lib_files(listing)
    paths = set(open(os.path.join(work, "new-paths.txt"), encoding="utf-8").read().split("\n")) - {""}
    recs = []
    for x in files:
        if x["Path"] not in paths:
            continue
        p, ext = os.path.join(local, x["Path"]), os.path.splitext(x["Name"])[1].lower()
        try:
            if ext == ".dfont":
                for i in range(1, len(ResourceReader(p).get("sfnt")) + 1):
                    recs.append(record(x["Path"], x["ID"], TTFont(p, res_name_or_index=i)))
            elif ext == ".pfb":
                t = T1Font(p)
                t.parse()
                fi = t.font.get("FontInfo", {})
                recs.append({"path": x["Path"], "id": x["ID"], "n0": str(fi.get("Notice", "")) or None,
                             "n1": str(fi.get("FamilyName", "")), "n6": str(t.font.get("FontName", ""))})
            else:
                f = TTCollection(p, lazy=True).fonts[0] if ext == ".ttc" else TTFont(p, lazy=True)
                recs.append(record(x["Path"], x["ID"], f))
        except Exception as e:  # noqa: BLE001
            print("unreadable:", x["Path"], e)
    os.makedirs(work, exist_ok=True)
    json.dump({"records": recs}, open(os.path.join(work, "audit.json"), "w", encoding="utf-8"))
    with open(os.path.join(work, "listing.psi"), "w", encoding="utf-8") as fh:  # license docs beside fonts
        fh.writelines(f"{x['Path']}|\n" for x in files)
    inv = os.path.join(work, "license-inventory.csv")
    py = sys.executable
    subprocess.run([py, "-I", os.path.join(HERE, "font_fix", "license_inventory.py"), os.path.join(work, "audit.json"),
                    os.path.join(work, "listing.psi"), inv], check=True)
    # build_registry looks for account-evidence.csv / ywft-house-ps.txt beside its inventory
    for f in ("account-evidence.csv", "ywft-house-ps.txt"):
        src = os.path.join("font-audit", f)
        open(os.path.join(work, f), "wb").write(open(src, "rb").read())
    subprocess.run([py, "-I", os.path.join(HERE, "font_fix", "build_registry.py"), inv,
                    "font-audit/purchase-records-from-gmail.csv", os.path.join(work, "built"),
                    "font-audit/license-tags.typeface-backup"], check=True)
    old = list(csv.DictReader(open(REG, encoding="utf-8")))
    add = list(csv.DictReader(open(os.path.join(work, "built", "license-by-file.csv"), encoding="utf-8")))
    inv_type = {(r["path"], r["postscript_name"]): r["license_type"] for r in csv.DictReader(open(inv, encoding="utf-8"))}
    for r in add:
        r["status"] = "library"
        # the Drive order-zip rule is desktop evidence; a file whose own license text says web-only stays web-only
        if inv_type.get((r["path"], r["postscript_name"]), "").startswith("Web only") and not r["license_type"].startswith("Web"):
            r["sources"] += " | kept Web only: embedded license text prohibits desktop use"
            r["license_type"], r["confidence"] = "Web only (desktop use prohibited)", "strong"
            if "web file" not in r["flags"]:
                r["flags"] = ", ".join(filter(None, [r["flags"], "web file"]))
        if r["path"].lower().endswith(".dfont") or re.match(
                r"(ArialMT|Arial-|Verdana|Calibri|TimesNewRoman|Jokerman|MatisseITC)", r["postscript_name"]):
            r["flags"] = ", ".join(filter(None, [r["flags"], "bundled with an OS/Office (licensed with that software)"]))
    rows = old + add
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "license-by-file.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(old[0].keys()))
        w.writeheader()
        w.writerows(rows)
    sys.path.insert(0, HERE)
    from font_registry_remap import RANK  # noqa: E402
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
    # Typeface tags from every library row (build_registry's own tag scheme)
    TAG = lambda t: "License/" + re.sub(r"\s*\(.*?\)", "", t).replace("/", "-").strip()  # noqa: E731
    tags = collections.defaultdict(set)
    for r in rows:
        ps = r["postscript_name"]
        if not ps or r["status"] != "library":
            continue
        tags[TAG(r["license_type"])].add(ps)
        tags["License/Confidence/" + r["confidence"].title()].add(ps)
        for f in filter(None, r["flags"].split(", ")):
            tags["License/Flag/" + f[0].upper() + f[1:]].add(ps)
    tf = json.load(open("font-audit/license-tags.typeface-backup", encoding="utf-8"))
    tf["tags"] = [t for t in tf["tags"] if not t["tag"]["name"].startswith("License")]
    tf["tags"].append({"tag": {"name": "License"}, "fonts": []})
    for name in sorted(tags):
        tf["tags"].append({"tag": {"name": name}, "fonts": sorted(tags[name])})
    json.dump(tf, open(os.path.join(out, "license-tags.typeface-backup"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"added {len(add)} rows ({len(recs)} faces scanned) -> {len(rows)} rows, {len(reg)} family folders")
    print("new rows by type:", collections.Counter(r["license_type"] for r in add).most_common())
    print("new rows by confidence:", collections.Counter(r["confidence"] for r in add).most_common())


if __name__ == "__main__":
    {"pick": pick, "build": build}[sys.argv[1]](*sys.argv[2:])
