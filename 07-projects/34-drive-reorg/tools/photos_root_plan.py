"""Plan moving loose files at the top of 03-Photos into 03-Photos/<year> by the date inside each file.

Year: EXIF DateTimeOriginal / DateTime (images incl. HEIC), video creation_time (ffprobe). No date ->
03-Photos/Undated. A file whose MD5 already exists elsewhere in Drive -> 99-Review/Duplicates. Non-media
(e.g. gallery HTML pages) -> 99-Review/Empty-or-Junk. Name clashes get " (2)". Read-only; writes a CSV.

Usage:
    .venv/Scripts/python -I tools/photos_root_plan.py <local-download-dir> assess/drive.json assess/photos-root-plan.csv
"""
import csv
import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

FFPROBE = os.environ.get("FFPROBE", "ffprobe")
MEDIA = {".jpg", ".jpeg", ".png", ".heic", ".gif", ".tif", ".tiff", ".webp", ".dng", ".srf", ".cr2", ".arw", ".nef",
         ".mov", ".mp4", ".m4v", ".avi"}
VID = {".mov", ".mp4", ".m4v", ".avi"}


def year_of(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in VID:
            t = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format_tags=creation_time", "-of", "csv=p=0",
                                path], capture_output=True, text=True, timeout=60).stdout.strip()
            return path, (t[:4] if t[:4].isdigit() and t[:4] > "1990" else ""), "video"
        import pillow_heif
        pillow_heif.register_heif_opener()
        with Image.open(path) as im:
            ex = im.getexif()
            v = ex.get_ifd(0x8769).get(36867) or ex.get(306)
            if v and str(v)[:4].isdigit() and str(v)[:4] > "1990":
                return path, str(v)[:4], "exif"
    except Exception:  # noqa: BLE001
        pass
    return path, "", "none"


def main(local, listing, out):
    xs = json.load(open(listing, encoding="utf-8"))
    root = [x for x in xs if not x["IsDir"] and x["Path"].startswith("03-Photos/") and x["Path"].count("/") == 1]
    md5_elsewhere = {}
    taken = {x["Path"].lower() for x in xs}
    root_paths = {x["Path"] for x in root}
    for x in xs:
        m = (x.get("Hashes") or {}).get("md5")
        # a live keeper must exist: ignore the loose files themselves and anything already in 99-Review
        if not x["IsDir"] and m and x["Path"] not in root_paths and not x["Path"].startswith("99-Review/"):
            md5_elsewhere.setdefault(m, x["Path"])
    with ProcessPoolExecutor() as ex:
        years = {os.path.basename(p): (y, how) for p, y, how in
                 ex.map(year_of, [os.path.join(local, x["Name"]) for x in root], chunksize=16)}
    plan, seen = [], {}
    for x in root:
        n, m = x["Name"], (x.get("Hashes") or {}).get("md5")
        ext = os.path.splitext(n)[1].lower()
        if ext not in MEDIA:
            dst, why = f"99-Review/Empty-or-Junk/{x['Path']}", "not a photo/video (export page)"
        elif m in md5_elsewhere or m in seen:
            dst, why = f"99-Review/Duplicates/{x['Path']}", "identical copy at " + (md5_elsewhere.get(m) or seen[m])
        else:
            y, how = years.get(n, ("", "none"))
            folder = f"03-Photos/{y}" if y else "03-Photos/Undated"
            dst, why = f"{folder}/{n}", f"dated by {how}" if y else "no date inside the file"
            s, e = os.path.splitext(dst)
            k = 2
            while dst.lower() in taken:
                dst, k = f"{s} ({k}){e}", k + 1
            seen[m] = dst
        taken.add(dst.lower())
        plan.append({"src": x["Path"], "dst": dst, "id": x["ID"], "reason": why})
    w = csv.DictWriter(open(out, "w", newline="", encoding="utf-8"), fieldnames=["src", "dst", "id", "reason"])
    w.writeheader()
    w.writerows(plan)
    print(len(plan), "files")
    print(sorted(Counter(p["dst"].split("/")[1] if p["dst"].startswith("03-Photos/") else p["dst"].split("/")[1]
                         for p in plan).items()))
    print(Counter(p["reason"].split(" at ")[0] for p in plan))
    print("renamed for clash:", sum(1 for p in plan if " (2)" in p["dst"] or " (3)" in p["dst"]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
