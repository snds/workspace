"""Recursive, read-only assessment of the Drive tree. Writes assess/assessment.json and prints a summary.

Usage:
    python -I tools/assess.py assess/drive.json assess
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

CAT = {"image": {".jpg", ".jpeg", ".png", ".gif", ".tif", ".tiff", ".heic", ".webp", ".bmp", ".dng", ".raw", ".avif"},
       "design": {".psd", ".ai", ".eps", ".svg", ".sketch", ".fig", ".xd", ".indd", ".idml", ".aep", ".c4d", ".blend",
                  ".abr", ".asl", ".pat", ".aco", ".dwg", ".skp", ".3ds", ".obj", ".fbx"},
       "font": {".otf", ".ttf", ".woff", ".woff2", ".pfb", ".pfm", ".afm", ".eot", ".ttc"},
       "audio": {".flac", ".mp3", ".wav", ".aiff", ".aif", ".m4a", ".ogg"},
       "video": {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".wmv", ".webm"},
       "document": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".txt", ".rtf", ".pages", ".key", ".ppt",
                    ".pptx", ".md", ".numbers", ".eml"},
       "archive": {".zip", ".7z", ".rar", ".gz", ".tar", ".iso", ".dmg"},
       "software": {".exe", ".msi", ".pkg", ".app", ".appx", ".msix", ".bin", ".dll"},
       "code": {".js", ".ts", ".py", ".css", ".html", ".htm", ".json", ".xml", ".map", ".jsx", ".tsx", ".php"}}
EXPECT = {"01-Documents": {"document"}, "02-Security": {"document"}, "03-Photos": {"image", "video"},
          "07-Images": {"image"}, "08-Videos": {"video"}, "09-Audio": {"audio"}, "12-Adult": {"image", "video"}}
DUMP = re.compile(r"backup|dump|\bold\b|archive|\bcopy\b|desktop|downloads?|from dropbox|onedrive|to-audit|misc|"
                  r"temp|untitled|new folder|unsorted|\bstuff\b", re.I)
JUNK = {"desktop.ini", ".ds_store", "thumbs.db", ".localized"}


def cat(ext):
    return next((c for c, s in CAT.items() if ext in s), "other")


def main(listing, out):
    xs = json.load(open(listing, encoding="utf-8"))
    files = [x for x in xs if not x["IsDir"]]
    dirs = [x["Path"] for x in xs if x["IsDir"]]
    live = [f for f in files if not f["Path"].startswith("99-Review/")]
    kids = defaultdict(list)
    for x in xs:
        kids[os.path.dirname(x["Path"])].append(x)
    sub = defaultdict(lambda: {"files": 0, "bytes": 0, "cats": Counter(), "maxdepth": 0})
    for f in files:
        parts = f["Path"].split("/")
        for d in range(1, min(len(parts), 4)):
            k = "/".join(parts[:d])
            s = sub[k]
            s["files"] += 1
            s["bytes"] += max(f["Size"], 0)
            s["cats"][cat(os.path.splitext(f["Name"])[1].lower())] += 1
            s["maxdepth"] = max(s["maxdepth"], len(parts))
    R = {}
    # 1. top and second levels
    R["levels"] = {k: {"files": v["files"], "GB": round(v["bytes"] / 1e9, 2), "maxdepth": v["maxdepth"],
                       "mix": v["cats"].most_common(4),
                       "loose_files": sum(1 for c in kids[k] if not c["IsDir"])}
                   for k, v in sub.items() if k.count("/") <= 1}
    # 2. off-type content inside typed top folders (3rd level granularity)
    off = []
    for k, v in sub.items():
        top = k.split("/")[0]
        if top in EXPECT and k.count("/") == 2 and v["files"] >= 20:
            bad = sum(n for c, n in v["cats"].items() if c not in EXPECT[top] and c != "other")
            if bad / v["files"] > 0.5:
                off.append((k, v["files"], round(v["bytes"] / 1e9, 2), v["cats"].most_common(2)))
    R["off_type"] = sorted(off, key=lambda t: -t[2])[:40]
    # 3. remaining exact duplicates outside 99-Review
    g = defaultdict(list)
    for f in live:
        m = (f.get("Hashes") or {}).get("md5")
        if m and f["Size"] > 0 and f["Name"].lower() not in JUNK:
            g[(m, f["Size"])].append(f["Path"])
    dg = [v for v in g.values() if len(v) > 1]
    pairs = Counter()
    for (m, s), v in ((k, v) for k, v in g.items() if len(v) > 1):
        tops = sorted({"/".join(p.split("/")[:2]) for p in v})
        pairs[" + ".join(tops[:3])] += s * (len(v) - 1)
    R["dups"] = {"groups": len(dg), "extra_files": sum(len(v) - 1 for v in dg),
                 "reclaim_GB": round(sum(s * (len(v) - 1) for (m, s), v in g.items() if len(v) > 1) / 1e9, 2),
                 "by_area_GB": [(k, round(b / 1e9, 2)) for k, b in pairs.most_common(20)]}
    # 4. wrapper chains (folder whose only child is a folder of the same name) and single-child chains
    wraps = [d for d in dirs if len(kids[d]) == 1 and kids[d][0]["IsDir"]
             and kids[d][0]["Name"].casefold() == os.path.basename(d).casefold() and not d.startswith("99-Review/")]
    R["wrappers"] = {"count": len(wraps), "examples": wraps[:25]}
    # 5. empty folders
    nonempty = set()
    for f in files:
        p = os.path.dirname(f["Path"])
        while p and p not in nonempty:
            nonempty.add(p)
            p = os.path.dirname(p)
    empt = [d for d in dirs if d not in nonempty and not d.startswith("99-Review/")]
    top_empty = [d for d in empt if os.path.dirname(d) not in set(empt)]
    R["empty"] = {"count": len(empt), "topmost": len(top_empty), "by_area": Counter("/".join(d.split("/")[:2]) for d in top_empty).most_common(10)}
    # 6. dump / backup style folders (outermost only)
    dumps = [d for d in dirs if DUMP.search(os.path.basename(d)) and not d.startswith("99-Review/")]
    outer = [d for d in dumps if not any(d.startswith(o + "/") for o in dumps if o != d)]
    R["dumps"] = sorted(((d, sub[d]["files"] if d in sub else sum(1 for f in live if f["Path"].startswith(d + "/")),
                          round((sub[d]["bytes"] if d in sub else sum(max(f["Size"], 0) for f in live if f["Path"].startswith(d + "/"))) / 1e9, 2))
                         for d in outer), key=lambda t: -t[2])[:40]
    # 7. same-named folders in several places (>= 10 files each, outside 99-Review)
    fc = Counter()
    for f in live:
        p = os.path.dirname(f["Path"])
        while p:
            fc[p] += 1
            p = os.path.dirname(p)
    by_name = defaultdict(list)
    for d in dirs:
        if not d.startswith("99-Review/") and fc[d] >= 10 and d.count("/") >= 1:
            by_name[re.sub(r"[^a-z0-9]", "", os.path.basename(d).casefold())].append(d)
    generic = {"images", "assets", "img", "fonts", "files", "pdf", "png", "jpg", "psd", "ai", "eps", "svg", "desktop",
               "web", "links", "source", "sourcefiles", "export", "exports", "resources", "icons", "screens", "photos",
               "video", "audio", "documents", "archive", "old", "final", "mobile", "pages", "thumbnails", "data",
               "documentfonts", "materials", "textures", "2d", "3d", "zoom"}
    R["same_named"] = sorted(((k, len(v), v[:4]) for k, v in by_name.items() if len(v) >= 2 and k not in generic and k),
                             key=lambda t: -t[1])[:40]
    # 8. loose files at category roots (level 2 and 3 folders with many loose files)
    loose = [(d, sum(1 for c in kids[d] if not c["IsDir"]), sum(1 for c in kids[d] if c["IsDir"]))
             for d in dirs if d.count("/") <= 2 and not d.startswith("99-Review")]
    R["loose"] = sorted([t for t in loose if t[1] >= 25 and t[2] >= 3], key=lambda t: -t[1])[:25]
    # 9. sibling naming inconsistency (same name differing only by case/spacing/punctuation)
    inc = []
    for d in set(os.path.dirname(x) for x in dirs):
        names = [os.path.basename(c["Path"]) for c in kids[d] if c["IsDir"]]
        groups = defaultdict(list)
        for n in names:
            groups[re.sub(r"[^a-z0-9]", "", n.casefold())].append(n)
        for k, v in groups.items():
            if len(v) > 1 and not d.startswith("99-Review"):
                inc.append((d or "(root)", v))
    R["sibling_variants"] = {"count": len(inc), "examples": inc[:30]}
    # 10. fonts folder conventions
    fd = [c for c in kids["04-Creative/05-Fonts"] if c["IsDir"]]
    conv = sum(1 for c in fd if any(k["Name"] in ("desktop", "web") for k in kids[c["Path"]]))
    perfile = [c["Name"] for c in fd if re.search(r"-(regular|bold|italic|light|medium|black|thin|semibold|\d{3})\w*$", c["Name"], re.I)]
    R["fonts"] = {"family_folders": len(fd), "with_desktop_or_web": conv, "flat": len(fd) - conv,
                  "style_named_folders": len(perfile), "examples": perfile[:15]}
    # 11. 99-Review
    rv = [f for f in files if f["Path"].startswith("99-Review/")]
    R["review"] = {"files": len(rv), "GB": round(sum(max(f["Size"], 0) for f in rv) / 1e9, 2),
                   "by_sub": [(k, round(b / 1e9, 2)) for k, b in Counter().items()]}
    rs = Counter()
    rn = Counter()
    for f in rv:
        k = "/".join(f["Path"].split("/")[:2])
        rs[k] += max(f["Size"], 0)
        rn[k] += 1
    R["review"]["by_sub"] = [(k, rn[k], round(b / 1e9, 2)) for k, b in rs.most_common()]
    json.dump(R, open(os.path.join(out, "assessment.json"), "w", encoding="utf-8"), indent=1, default=list)
    print(json.dumps({k: R[k] for k in ("dups", "wrappers", "empty", "fonts", "review")}, indent=1, default=list)[:6000])


if __name__ == "__main__":
    main(*sys.argv[1:3])
