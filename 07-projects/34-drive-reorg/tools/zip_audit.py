"""Read-only zip audit for Google Drive (zip-plan.md steps 1-3). Changes nothing in Drive.

1. Downloads in-scope zips in ~20 GB batches to a scratch folder, reads every entry (name, size, CRC32,
   and MD5 by decompressing), then deletes the batch. Resumable: zips already in zip-contents.csv are skipped.
2. Looks up each entry's MD5 + size anywhere in Drive and grades each zip: fully / partly / not extracted,
   where its files live (sibling folder, elsewhere, 99-Review), and a content category from file types.

Usage:
    python -I tools/zip_audit.py read  <listing.json> <scratch-dir> zips/
    python -I tools/zip_audit.py grade <listing.json> zips/
"""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

RCLONE = os.environ.get("RCLONE_EXE", "rclone")
BATCH = 20e9
CATS = {"image": {".jpg", ".jpeg", ".png", ".gif", ".tif", ".tiff", ".heic", ".webp", ".bmp", ".psd", ".raw", ".dng"},
        "audio": {".flac", ".mp3", ".wav", ".aiff", ".aif", ".m4a", ".ogg", ".alac"},
        "video": {".mp4", ".mov", ".m4v", ".avi", ".mkv"},
        "font": {".otf", ".ttf", ".woff", ".woff2", ".pfb", ".pfm", ".afm", ".eot"},
        "document": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".txt", ".rtf", ".pages", ".key", ".ppt", ".pptx"},
        "design": {".ai", ".eps", ".svg", ".sketch", ".fig", ".xd", ".indd", ".idml", ".abr", ".asl", ".pat", ".aco"},
        "software": {".exe", ".msi", ".dmg", ".pkg", ".app", ".dll", ".jar", ".bundle"}}


def in_scope(listing):
    xs = json.load(open(listing, encoding="utf-8"))
    return [x for x in xs if not x["IsDir"] and x["Name"].lower().endswith(".zip")
            and not x["Path"].startswith(("99-Review/", "10-Gaming/"))]


def read_zip(args):
    local, path = args
    rows, err = [], ""
    try:
        with zipfile.ZipFile(local) as zf:
            for i in zf.infolist():
                if i.is_dir() or i.filename.startswith("__MACOSX/") or "/._" in "/" + i.filename:
                    continue
                h = hashlib.md5()
                with zf.open(i) as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                rows.append({"zip": path, "entry": i.filename, "size": i.file_size, "crc32": f"{i.CRC:08x}",
                             "md5": h.hexdigest()})
    except Exception as e:  # noqa: BLE001  (corrupt, encrypted, not really a zip, ...)
        err = f"{e.__class__.__name__}: {e}"[:200]
    return path, rows, err


def cmd_read(listing, scratch, out):
    os.makedirs(out, exist_ok=True)
    zips = sorted(in_scope(listing), key=lambda x: x["Path"])
    cpath, epath = os.path.join(out, "zip-contents.csv"), os.path.join(out, "zip-errors.csv")
    done = set()
    for p in (cpath, epath):
        if os.path.exists(p):
            done |= {r["zip"] for r in csv.DictReader(open(p, encoding="utf-8"))}
    todo = [z for z in zips if z["Path"] not in done]
    print(f"in scope {len(zips)} zips {sum(z['Size'] for z in zips) / 1e9:.1f} GB; to read {len(todo)}", flush=True)
    cw = csv.DictWriter(open(cpath, "a", newline="", encoding="utf-8"),
                        fieldnames=["zip", "entry", "size", "crc32", "md5"])
    ew = csv.DictWriter(open(epath, "a", newline="", encoding="utf-8"), fieldnames=["zip", "error"])
    if not done:
        cw.writeheader()
        ew.writeheader()
    batch, size, n = [], 0, 0
    for z in todo + [None]:
        if z is not None:
            batch.append(z)
            size += z["Size"]
        if batch and (z is None or size >= BATCH):
            lst = os.path.join(scratch, "files-from.txt")
            os.makedirs(scratch, exist_ok=True)
            open(lst, "w", encoding="utf-8").write("\n".join(b["Path"] for b in batch) + "\n")
            dl = os.path.join(scratch, "dl")
            subprocess.run([RCLONE, "copy", "gdrive:", dl, "--files-from-raw", lst, "--transfers", "16",
                            "--checkers", "16"], check=False)
            with ProcessPoolExecutor() as ex:
                for path, rows, err in ex.map(read_zip, [(os.path.join(dl, b["Path"]), b["Path"]) for b in batch]):
                    if err:
                        ew.writerow({"zip": path, "error": err})
                    cw.writerows(rows)
            shutil.rmtree(dl, ignore_errors=True)
            n += len(batch)
            print(f"read {n}/{len(todo)} zips", flush=True)
            batch, size = [], 0


def category(exts):
    c = Counter()
    for e, k in exts.items():
        for cat, s in CATS.items():
            if e in s:
                c[cat] += k
    return c.most_common(1)[0][0] if c else "other"


def cmd_grade(listing, out):
    xs = json.load(open(listing, encoding="utf-8"))
    idx = defaultdict(list)
    for x in xs:
        m = (x.get("Hashes") or {}).get("md5")
        if not x["IsDir"] and m and x["Size"] > 0:
            idx[(m, x["Size"])].append(x["Path"])
    dirs = {x["Path"] for x in xs if x["IsDir"]}
    entries = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(out, "zip-contents.csv"), encoding="utf-8")):
        entries[r["zip"]].append(r)
    errors = {r["zip"]: r["error"] for r in csv.DictReader(open(os.path.join(out, "zip-errors.csv"), encoding="utf-8"))}
    report, missing_rows = [], []
    for z in in_scope(listing):
        p, es = z["Path"], entries.get(z["Path"], [])
        sib = p[:-4] if p[:-4] in dirs else ""
        real = [e for e in es if int(e["size"]) > 0]
        found, where = 0, Counter()
        for e in real:
            hits = [h for h in idx.get((e["md5"], int(e["size"])), []) if h != p]
            if hits:
                found += 1
                h = next((h for h in hits if sib and h.startswith(sib + "/")), None) or \
                    next((h for h in hits if not h.startswith("99-Review/")), hits[0])
                where["sibling folder" if sib and h.startswith(sib + "/") else
                      "99-Review" if h.startswith("99-Review/") else "elsewhere in Drive"] += 1
            else:
                missing_rows.append({"zip": p, "entry": e["entry"], "size": e["size"], "md5": e["md5"]})
        if p in errors:
            status = "unreadable"
        elif not real:
            status = "empty"
        elif found == len(real):
            status = "fully extracted"
        elif found:
            status = "partly extracted"
        else:
            status = "not extracted"
        exts = Counter(os.path.splitext(e["entry"])[1].lower() for e in real)
        report.append({"zip": p, "size": z["Size"], "entries": len(real), "found_in_drive": found, "status": status,
                       "found_where": "; ".join(f"{k}: {v}" for k, v in where.most_common()),
                       "sibling_folder": sib, "content": category(exts), "top_ext": ",".join(e for e, _ in exts.most_common(3)),
                       "error": errors.get(p, "")})
    rp = os.path.join(out, "zip-report.csv")
    csv.DictWriter(open(rp, "w", newline="", encoding="utf-8"), fieldnames=list(report[0].keys())).writeheader()
    w = csv.DictWriter(open(rp, "a", newline="", encoding="utf-8"), fieldnames=list(report[0].keys()))
    w.writerows(report)
    mw = csv.DictWriter(open(os.path.join(out, "zip-missing-entries.csv"), "w", newline="", encoding="utf-8"),
                        fieldnames=["zip", "entry", "size", "md5"])
    mw.writeheader()
    mw.writerows(missing_rows)
    print(f"zips {len(report)}")
    for s, n in Counter(r["status"] for r in report).most_common():
        b = sum(r["size"] for r in report if r["status"] == s)
        print(f"  {n:5d}  {b / 1e9:6.1f} GB  {s}")
    print("content:", Counter(r["content"] for r in report).most_common())


if __name__ == "__main__":
    {"read": cmd_read, "grade": cmd_grade}[sys.argv[1]](*sys.argv[2:])
