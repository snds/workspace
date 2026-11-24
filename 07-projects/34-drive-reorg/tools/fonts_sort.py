"""Plan sorting 05-Fonts/Unsorted into the <Family>/desktop|web layout, with dedupe. Read-only; writes a CSV.

Family comes from the font's own name table (typographic family, nameID 16, else nameID 1), or from a
Type 1 font dict (FamilyName), or an AFM's FamilyName; PFM files follow their PFB/AFM twin by stem.
Existing family folders are matched case/space/punctuation-insensitively. A file whose MD5 already
exists anywhere in 05-Fonts is staged to 99-Review/Duplicates. Name clashes get " (2)".

Usage:
    .venv/Scripts/python -I tools/fonts_sort.py <local-unsorted-dir> icloud/verify/gdrive-flatten.json fonts-sort-plan.csv
"""
import csv
import hashlib
import json
import os
import re
import sys
from collections import Counter

from fontTools.ttLib import TTFont

FONTS = "04-Creative/05-Fonts"
WEB = {".woff", ".woff2", ".eot", ".svg"}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.casefold())


def family_of(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in (".ttf", ".otf", ".woff", ".woff2", ".ttc"):
            f = TTFont(path, fontNumber=0, lazy=True)
            n = f["name"]
            fam = n.getDebugName(16) or n.getDebugName(1)
            return (fam or "").strip(), (n.getDebugName(6) or "").strip()
        if ext == ".pfb":
            from fontTools.t1Lib import T1Font
            try:
                t = T1Font(path)
                t.parse()
                fi = t.font.get("FontInfo", {})
                return str(fi.get("FamilyName", "")).strip(), str(t.font.get("FontName", "")).strip()
            except Exception:  # noqa: BLE001  fall back to the clear-text header
                head = open(path, "rb").read(20000).decode("latin-1")
                fam = re.search(r"/FamilyName\s*\((.*?)\)", head)
                ps = re.search(r"/FontName\s*/(\S+)", head)
                return (fam.group(1).strip() if fam else ""), (ps.group(1).strip() if ps else "")
        if ext == ".pfm":
            import struct
            b = open(path, "rb").read()

            def cstr(off):
                return b[off:b.index(b"\0", off)].decode("latin-1").strip() if 0 < off < len(b) else ""
            # dfFace (offset 105) = Windows family name; dfDriverInfo (offset 139) = PostScript name
            return cstr(struct.unpack_from("<I", b, 105)[0]), cstr(struct.unpack_from("<I", b, 139)[0])
        if ext == ".afm":
            txt = open(path, encoding="latin-1").read(4000)
            fam = re.search(r"^FamilyName\s+(.+)$", txt, re.M)
            ps = re.search(r"^FontName\s+(.+)$", txt, re.M)
            return (fam.group(1).strip() if fam else ""), (ps.group(1).strip() if ps else "")
    except Exception:  # noqa: BLE001
        pass
    return "", ""


def main(local, listing, out):
    xs = json.load(open(listing, encoding="utf-8"))
    # the font session's audit: PostScript name -> family folder it chose, and names present as OTF/TTF
    ps_folder, ps_modern = {}, set()
    audit = os.path.join(os.path.dirname(__file__), "..", "font-audit", "license-by-file.csv")
    for r in csv.DictReader(open(audit, encoding="utf-8")):
        ps = r["postscript_name"].strip()
        if not ps or "/" not in r["path"]:
            continue
        ps_folder.setdefault(ps.casefold(), r["path"].split("/")[0])
        if os.path.splitext(r["path"])[1].lower() in (".otf", ".ttf", ".ttc", ".otc"):
            ps_modern.add(ps.casefold())
    existing_md5 = {}
    folders = {}
    taken = set()
    for x in xs:
        p = x["Path"]
        if not p.startswith(FONTS + "/") or p.startswith(FONTS + "/Unsorted/") or p.startswith(FONTS + "/From-iCloud/"):
            continue
        rel = p[len(FONTS) + 1:]
        if x["IsDir"] and "/" not in rel:
            folders.setdefault(norm(rel), rel)
        if not x["IsDir"]:
            taken.add(p.lower())
            m = (x.get("Hashes") or {}).get("md5")
            if m:
                existing_md5.setdefault(m, p)
    files = sorted(os.path.join(dp, f) for dp, _, fs in os.walk(local) for f in fs)
    info = {}
    for f in files:
        rel = os.path.relpath(f, local).replace("\\", "/")
        md5 = hashlib.md5(open(f, "rb").read()).hexdigest()
        fam, ps = family_of(f)
        info[rel] = {"md5": md5, "family": fam, "ps": ps, "ext": os.path.splitext(f)[1].lower()}
    # PFM/EOT/SVG and unreadable files inherit the family of a same-stem sibling that has one
    by_stem = {}
    for rel, i in info.items():
        if i["family"]:
            by_stem.setdefault(os.path.splitext(os.path.basename(rel))[0].casefold(), i["family"])
    for rel, i in info.items():
        if not i["family"]:
            i["family"] = by_stem.get(os.path.splitext(os.path.basename(rel))[0].casefold(), "")
    plan, seen = [], {}
    for rel, i in info.items():
        name = os.path.basename(rel)
        if i["md5"] in existing_md5:
            plan.append({**i, "src": rel, "dst": f"99-Review/Duplicates/{FONTS}/Unsorted/{rel}",
                         "action": "duplicate of " + existing_md5[i["md5"]]})
            continue
        if i["md5"] in seen:
            plan.append({**i, "src": rel, "dst": f"99-Review/Duplicates/{FONTS}/Unsorted/{rel}",
                         "action": "duplicate of " + seen[i["md5"]]})
            continue
        psk = i["ps"].casefold()
        if i["ext"] in (".pfb", ".pfm", ".afm") and psk and psk in ps_modern:
            # Type 1 copy of a font the library already has as OpenType/TrueType (Adobe dropped Type 1 in 2023)
            plan.append({**i, "src": rel, "dst": f"99-Review/Superseded-Versions/{FONTS}/Unsorted/{rel}",
                         "action": "type1 superseded: same PostScript name exists as OpenType/TrueType"})
            continue
        if not i["family"] and not (psk and psk in ps_folder):
            plan.append({**i, "src": rel, "dst": "", "action": "no family name found; left in Unsorted"})
            continue
        folder = (ps_folder.get(psk) if psk else None) or folders.get(norm(i["family"])) \
            or re.sub(r'[<>:"/\\|?*]', "", i["family"]).strip()
        sub = "web" if i["ext"] in WEB else "desktop"
        dst = f"{FONTS}/{folder}/{sub}/{name}"
        s, e = os.path.splitext(dst)
        k = 2
        while dst.lower() in taken:
            dst, k = f"{s} ({k}){e}", k + 1
        taken.add(dst.lower())
        seen[i["md5"]] = dst
        plan.append({**i, "src": rel, "dst": dst,
                     "action": "existing family folder" if folder in folders.values() else "new family folder"})
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["src", "dst", "action", "family", "ps", "ext", "md5"])
        w.writeheader()
        w.writerows(plan)
    c = Counter(p["action"].split(" of ")[0].split(":")[0] for p in plan)
    print(f"{len(plan)} files:", dict(c))
    print("new family folders:", len({p['dst'].split('/')[2] for p in plan if p['action'] == 'new family folder'}))
    print("renamed for clash:", sum(1 for p in plan if re.search(r" \(\d+\)\.\w+$", p["dst"])))


if __name__ == "__main__":
    main(*sys.argv[1:4])
