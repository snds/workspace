"""Plan copying iCloud-only photos/videos into Google Drive 03-Photos/<year>. Read-only; writes a CSV.

Year = EXIF DateTimeOriginal (images, HEIC included) or the video's creation_time; falls back to
file modified time. Shared albums go to 03-Photos/Shared/<album>. Items already in Google Drive and
second copies of exact duplicates are skipped. Name clashes get " (iCloud)" (never overwrite).

Usage:
    .venv/Scripts/python -I tools/photos_plan.py <root> icloud/photos/photos-inventory.csv \
        phase5/final/drive-inventory.csv icloud/photos
"""
import csv
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

VID = {".mov", ".mp4", ".m4v"}
FFPROBE = os.environ.get("FFPROBE", "ffprobe")


def taken_year(args):
    root, rel, ext, mtime = args
    p = os.path.join(root, rel)
    try:
        if ext in VID:
            t = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format_tags=creation_time",
                                "-of", "csv=p=0", p], capture_output=True, text=True, timeout=60).stdout.strip()
            if t[:4].isdigit():
                return rel, t[:4], "video"
        else:
            import pillow_heif
            pillow_heif.register_heif_opener()
            with Image.open(p) as im:
                ex = im.getexif()
                v = ex.get_ifd(0x8769).get(36867) or ex.get(306)  # DateTimeOriginal, else DateTime
                if v and str(v)[:4].isdigit():
                    return rel, str(v)[:4], "exif"
    except Exception:  # noqa: BLE001
        pass
    return rel, mtime[:4], "file-date"


def main(root, inv, gd_inv, out):
    rows = list(csv.DictReader(open(inv, encoding="utf-8")))
    gd = {r["path"].lower() for r in csv.DictReader(open(gd_inv, encoding="utf-8"))}
    seen, cand = set(), []
    for r in sorted(rows, key=lambda r: r["path"]):
        if r["local"] != "y" or r["ext"] == ".ini" or int(r["in_gdrive"]) or int(r["size"]) == 0:
            continue
        k = (r["md5"], r["size"])
        if k in seen:
            continue  # second copy of an exact duplicate
        seen.add(k)
        cand.append(r)
    with ProcessPoolExecutor() as ex:
        years = {rel: (y, how) for rel, y, how in
                 ex.map(taken_year, [(root, r["path"], r["ext"], r["modified"]) for r in cand], chunksize=16)}
    used, plan = set(), []
    for r in cand:
        parts = r["path"].split("/")
        y, how = years[r["path"]]
        if parts[0] == "Shared" and len(parts) > 2:
            folder, how = f"03-Photos/Shared/{parts[1]}", "shared-album"
        else:
            folder = f"03-Photos/{y}"
        dst = f"{folder}/{r['name']}"
        if dst.lower() in gd or dst.lower() in used:
            s, e = os.path.splitext(dst)
            n, dst = 1, f"{s} (iCloud){e}"
            while dst.lower() in gd or dst.lower() in used:
                n += 1
                dst = f"{s} (iCloud {n}){e}"
        used.add(dst.lower())
        plan.append({"src": r["path"], "dst": dst, "size": r["size"], "md5": r["md5"], "dated_by": how})
    with open(os.path.join(out, "photos-copy-plan.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(plan[0].keys()))
        w.writeheader()
        w.writerows(plan)
    from collections import Counter
    print(f"plan: {len(plan)} items {sum(int(x['size']) for x in plan) / 1e9:.2f} GB")
    print("by folder:", sorted(Counter(x["dst"].rsplit("/", 1)[0] for x in plan).items()))
    print("dated by:", Counter(x["dated_by"] for x in plan))
    print("renamed for clash:", sum(1 for x in plan if "(iCloud" in x["dst"]))


if __name__ == "__main__":
    main(*sys.argv[1:5])
