"""Phase 2 analysis over drive-inventory.csv. Read-only; writes CSV/JSON findings.

Usage:
    python -I tools/analyze.py phase1/drive-inventory.csv phase2
"""
import csv
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

ME = "hello@snds.design"
JUNK_NAMES = {"desktop.ini", "thumbs.db", ".ds_store", "icon\r", ".localized"}
JUNK_EXT = {".tmp", ".crdownload", ".part", ".partial", ".download"}
EMPLOYER_RE = re.compile(r"(?<!ec)(?<!people )(?<!people-)(?<!user-)(?<!user )centric|cpes", re.I)
DUMP_TOP = {"From iCloud Drive", "old-legion", "00-Misc", "99-Review"}
WEAK_SEG_RE = re.compile(r"(^|[\s_\-])(copy|backup|old|archive|dup|duplicate|downloads?|temp|misc)([\s_\-]|$)|\(\d+\)", re.I)
VERSION_RE = re.compile(
    r"^(copy of\s+)+|\s*\(\d+\)|[\s_\-]*v\d+(\.\d+)*|[\s_\-]*(final[\s_\-]*)+|[\s_\-]*(19|20)\d{2}[\-_]?\d{2}[\-_]?\d{2}"
    r"|[\s_\-]*\d{2}[\-_]\d{2}[\-_]\d{2,4}|[\s_\-]+copy(\s*\d+)?$|[\s_\-]*(rev|draft)\d*$",
    re.I)
GDOC_TO_OFFICE = {
    "application/vnd.google-apps.document": {".docx", ".doc", ".odt", ".rtf"},
    "application/vnd.google-apps.spreadsheet": {".xlsx", ".xls", ".ods", ".csv"},
    "application/vnd.google-apps.presentation": {".pptx", ".ppt", ".odp", ".key"},
}
# Canonical homes chosen after the 2026-10-12 visual review (lower score = preferred keeper)
CANON_BIAS = [("Creative/Reference/Star Trek/LCARS/", -1000), ("Creative/Reference/LCARS/", 200),
              ("Images/Wallpapers/Picard LCARS Wallpapers/", 200), ("Creative/Reference/Star Trek/12th Fleet/", 300)]
# Packaged layouts / web exports keep their own copies on purpose (InDesign Links, flipbook renditions)
PACKAGE_RE = re.compile(r"(^|/)(Links|Document fonts)(/|$)|/files/(assets|mobile)/|/HTML/|_files(/|$)"
                        r"|/LCARS/\d{3}_[^/]+/", re.I)  # numbered LCARS kits carry their own font + licence
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2", ".pfb", ".pfm", ".afm", ".eot"}


def load(path):
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["size"] = int(r["size"])
        r["depth"] = int(r["depth"])
        r["top"] = r["path"].split("/")[0] if "/" in r["path"] else "(root)"
        r["parent"] = os.path.dirname(r["path"])
    return rows


def is_employer(r):
    return bool(EMPLOYER_RE.search(r["path"]))


def keeper_score(path, modified):
    """Lower is better. Sorted ascending, then by newest modified."""
    segs = path.split("/")
    score = 0
    if segs[0] in DUMP_TOP or segs[0].startswith("00"):
        score += 100
    if len(segs) == 1:
        score += 50  # loose root file
    score += 10 * sum(1 for s in segs if WEAK_SEG_RE.search(s))
    if len(segs) > 5:
        score += len(segs) - 5
    score += sum(b for pre, b in CANON_BIAS if path.startswith(pre))
    if PACKAGE_RE.search(path):
        score += 50
    return (score, "".join(chr(0x10FFFF - ord(c)) for c in modified[:19]))  # newest first


def pick_keeper(members):
    return sorted(members, key=lambda r: keeper_score(r["path"], r["modified"]))[0]


def main(inv, out):
    os.makedirs(out, exist_ok=True)
    rows = load(inv)
    mine = [r for r in rows if (r["owner"] in ("", ME))]
    employer = [r for r in mine if is_employer(r)]
    emp_paths = {r["path"] for r in employer}
    work = [r for r in mine if r["path"] not in emp_paths and not any(r["path"].startswith(p + "/") for p in emp_paths if p)]
    files = [r for r in work if r["is_dir"] == "n"]
    dirs = [r for r in work if r["is_dir"] == "y"]
    by_path = {r["path"]: r for r in work}
    stats = {"items": len(rows), "files": sum(1 for r in rows if r["is_dir"] == "n"),
             "folders": sum(1 for r in rows if r["is_dir"] == "y"),
             "bytes": sum(max(r["size"], 0) for r in rows if r["is_dir"] == "n"),
             "not_mine": len(rows) - len(mine), "employer_items": len(employer)}

    # ---------- junk ----------
    junk = []
    for r in files:
        n = r["name"].lower()
        if n in JUNK_NAMES or n.startswith("._") or n.startswith("~$") or r["ext"] in JUNK_EXT:
            junk.append((r, "os/temp junk"))
        elif r["size"] == 0 and r["google_native"] == "n":
            junk.append((r, "zero-byte"))
    junk_ids = {r["id"] for r, _ in junk}

    # ---------- folder-level duplicate trees ----------
    desc = defaultdict(list)
    for r in files:
        if r["id"] in junk_ids:
            continue
        p = r["parent"]
        while p:
            desc[p].append(r)
            p = os.path.dirname(p)
    sig = {}
    for d, fl in desc.items():
        if any(not f["md5"] for f in fl):
            continue  # holds Google-native files; can't verify bytes
        items = sorted((f["path"][len(d) + 1:], f["md5"], f["size"]) for f in fl)
        sig[d] = (hashlib.sha1(json.dumps(items).encode()).hexdigest(), sum(f["size"] for f in fl), len(fl))
    groups = defaultdict(list)
    for d, (h, b, n) in sig.items():
        groups[h].append(d)
    dup_dirs = {d for g in groups.values() if len(g) > 1 for d in g}
    folder_groups = []
    for h, members in groups.items():
        if len(members) < 2:
            continue
        # report only maximal groups: skip if every member's parent is itself a duplicated folder
        if all(os.path.dirname(m) in dup_dirs for m in members):
            continue
        mrows = [by_path.get(m, {"path": m, "modified": ""}) for m in members]
        keep = pick_keeper(mrows)
        b, n = sig[members[0]][1], sig[members[0]][2]
        folder_groups.append({"keeper": keep["path"], "staged": sorted(m for m in members if m != keep["path"]),
                              "files_each": n, "bytes_each": b, "reclaim": b * (len(members) - 1)})
    folder_groups.sort(key=lambda g: -g["reclaim"])
    staged_dirs = {s for g in folder_groups for s in g["staged"]}

    def under_staged_dir(path):
        p = os.path.dirname(path)
        while p:
            if p in staged_dirs:
                return True
            p = os.path.dirname(p)
        return False

    # ---------- file-level exact duplicates ----------
    fg = defaultdict(list)
    for r in files:
        if r["md5"] and r["size"] > 0 and r["id"] not in junk_ids:
            fg[(r["md5"], r["size"])].append(r)
    file_groups = []
    for (md5, size), members in fg.items():
        # copies inside a staged duplicate folder travel with that folder; decide among the rest
        members = [m for m in members if not under_staged_dir(m["path"])]
        if len(members) < 2:
            continue
        keep = pick_keeper(members)
        staged = [m for m in members if m is not keep]
        file_groups.append({"md5": md5, "size": size, "keeper": keep["path"], "keeper_id": keep["id"],
                            "staged": [(m["path"], m["id"]) for m in staged],
                            "reclaim": size * len(staged),
                            "keeper_in_dump": keeper_score(keep["path"], "")[0] >= 100})
    file_groups.sort(key=lambda g: -g["reclaim"])

    # ---------- same content, different format ----------
    by_folder = defaultdict(list)
    for r in files:
        by_folder[r["parent"]].append(r)
    fmt_pairs = []
    for folder, fl in by_folder.items():
        stems = defaultdict(list)
        for r in fl:
            stems[os.path.splitext(r["name"])[0].strip().lower()].append(r)
        for stem, fls in stems.items():
            if len(fls) < 2:
                continue
            kinds = {("gdoc" if f["google_native"] == "y" else "") + f["ext"] for f in fls}
            reason = None
            if any(k.startswith("gdoc") for k in kinds) and any(not k.startswith("gdoc") for k in kinds):
                reason = "google-native + office/pdf copy"
            elif ".pdf" in kinds and kinds & {".docx", ".doc", ".pptx", ".key", ".pages", ".md", ".xlsx"}:
                reason = "pdf export beside source"
            elif {".png", ".jpg"} <= kinds or {".png", ".jpeg"} <= kinds:
                reason = "png + jpg same name (name match only; no perceptual hash)"
            if reason:
                fmt_pairs.append({"folder": folder, "stem": stem, "reason": reason,
                                  "files": [(f["name"], f["size"], f["modified"][:10]) for f in fls]})
    # zip beside its extracted folder
    dir_set = {d["path"] for d in dirs}
    zip_pairs = []
    for r in files:
        if r["ext"] == ".zip":
            sib = os.path.join(r["parent"], os.path.splitext(r["name"])[0]).replace("\\", "/").lstrip("/")
            if sib in dir_set:
                zip_pairs.append({"zip": r["path"], "folder": sib, "zip_size": r["size"]})
    zip_pairs.sort(key=lambda z: -z["zip_size"])
    # fonts duplicated across folders (same file name, different folders)
    font_names = defaultdict(set)
    for r in files:
        if r["ext"] in FONT_EXT and not under_staged_dir(r["path"]):
            font_names[os.path.splitext(r["name"])[0].lower()].add(r["parent"])
    font_spread = Counter({k: len(v) for k, v in font_names.items() if len(v) > 2})

    # ---------- version series ----------
    series = []
    for folder, fl in by_folder.items():
        gs = defaultdict(list)
        for r in fl:
            if r["id"] in junk_ids:
                continue
            stem, ext = os.path.splitext(r["name"])
            base = VERSION_RE.sub("", stem).strip(" _-").lower()
            if base:
                gs[(base, ext.lower())].append(r)
        for (base, ext), fls in gs.items():
            if len(fls) < 2 or len({f["md5"] for f in fls if f["md5"]}) < 2 and all(f["md5"] for f in fls):
                continue  # identical bytes are handled as exact duplicates
            if not any(VERSION_RE.search(os.path.splitext(f["name"])[0]) for f in fls):
                continue
            fls.sort(key=lambda f: f["modified"], reverse=True)
            sizes = [max(f["size"], 0) for f in fls]
            ambiguous = (max(sizes) > 0 and min(sizes) / max(sizes) < 0.5) or fls[0]["size"] < max(sizes) * 0.8
            series.append({"folder": folder, "base": base + ext, "latest": fls[0]["name"],
                           "older": [f["name"] for f in fls[1:]], "ambiguous": ambiguous,
                           "older_bytes": sum(max(f["size"], 0) for f in fls[1:]),
                           "files": [(f["name"], f["size"], f["modified"][:10]) for f in fls]})
    series.sort(key=lambda s: -s["older_bytes"])

    # ---------- structure ----------
    child_count = Counter(r["parent"] for r in work)
    file_count = Counter()
    for r in files:
        if r["id"] in junk_ids:
            continue
        p = r["parent"]
        while p:
            file_count[p] += 1
            p = os.path.dirname(p)
    empty = sorted(d["path"] for d in dirs if file_count[d["path"]] == 0)
    single = sorted(d["path"] for d in dirs if child_count[d["path"]] == 1)
    deep = Counter("/".join(d["path"].split("/")[:3]) for d in dirs if d["depth"] > 4)
    root_files = sorted(r["path"] for r in files if r["depth"] == 1)
    top_dirs = sorted(d["path"] for d in dirs if d["depth"] == 1)
    second = sorted(d["path"] for d in dirs if d["depth"] == 2)
    name_issues = [p for p in top_dirs + second
                   if re.search(r"\s-\s|^\d{2}\s|\s{2,}|^\s|\s$", p.split("/")[-1]) or p.split("/")[-1].startswith("00")]

    shared = [r for r in work if r["shared"] == "y"]
    # where sharing was set: shared item whose parent isn't shared the same way
    share_roots = [r for r in shared if by_path.get(r["parent"], {}).get("share_with") != r["share_with"]]

    def top_sum(items, key):
        c = Counter()
        for it in items:
            c[it[key]] += 1
        return c.most_common()

    report = {
        "stats": stats,
        "reclaim": {"folder_trees": sum(g["reclaim"] for g in folder_groups),
                    "files": sum(g["reclaim"] for g in file_groups),
                    "junk": sum(max(r["size"], 0) for r, _ in junk)},
        "counts": {"folder_groups": len(folder_groups), "folder_staged": len(staged_dirs),
                   "file_groups": len(file_groups), "file_staged": sum(len(g["staged"]) for g in file_groups),
                   "fmt_pairs": len(fmt_pairs), "zip_pairs": len(zip_pairs), "series": len(series),
                   "series_ambiguous": sum(1 for s in series if s["ambiguous"]),
                   "junk": len(junk), "empty_dirs": len(empty), "single_child": len(single),
                   "deep_dirs": sum(deep.values()), "shared": len(shared), "share_roots": len(share_roots)},
        "junk_by_reason": Counter(why for _, why in junk),
        "junk_by_top": top_sum([r for r, _ in junk], "top"),
        "deep_by_branch": deep.most_common(30),
        "root_files": root_files,
        "top_dirs": top_dirs,
        "second_level": second,
        "name_issues": name_issues,
        "employer": sorted(r["path"] for r in employer if not any(r["path"].startswith(e + "/") for e in emp_paths)),
        "share_roots": [(r["path"], r["is_dir"], r["share_with"]) for r in share_roots],
        "font_spread_top": font_spread.most_common(25),
        "files_by_top": top_sum(files, "top"),
    }
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1, default=list)
    for name, data in [("folder-dup-groups", folder_groups), ("file-dup-groups", file_groups),
                       ("format-pairs", fmt_pairs), ("zip-pairs", zip_pairs), ("version-series", series),
                       ("empty-dirs", empty), ("single-child-dirs", single),
                       ("junk", [(r["path"], r["id"], r["size"], why) for r, why in junk])]:
        with open(os.path.join(out, name + ".json"), "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1)
    print(json.dumps({k: report[k] for k in ("stats", "reclaim", "counts")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
