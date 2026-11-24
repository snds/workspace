"""Visual duplicate review for the local iCloud Photos folder. Read-only: nothing is moved or deleted.

Images: pHash + dHash (both must be close). Videos: duration (within 1.5 s) plus pHash of frames at
10/50/90 % (all three close). Cloud-only placeholders are skipped and listed. Writes groups JSON and
contact sheets for eyeballing.

Usage:
    .venv/Scripts/python -I tools/photos_visual.py <root> icloud/photos/photos-inventory.csv icloud/photos
"""
import csv
import io
import json
import os
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import imagehash
from PIL import Image, ImageDraw, ImageOps, ImageStat

Image.MAX_IMAGE_PIXELS = None
IMG = {".jpg", ".jpeg", ".heic", ".png", ".webp", ".gif", ".tif", ".tiff", ".avif", ".dng"}
VID = {".mov", ".mp4", ".m4v"}
P_IMG, D_IMG, P_VID = 8, 10, 10
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")


def img_fp(path):
    import pillow_heif
    pillow_heif.register_heif_opener()
    try:
        with Image.open(path) as im:
            im.seek(0)
            g = ImageOps.exif_transpose(im).convert("L")
            g.thumbnail((512, 512))
            if ImageStat.Stat(g).stddev[0] < 6:
                return None, "flat"
            return (int(str(imagehash.phash(g)), 16), int(str(imagehash.dhash(g)), 16)), ""
    except Exception as e:  # noqa: BLE001
        return None, f"unreadable: {e.__class__.__name__}"


def vid_fp(path):
    try:
        d = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                 capture_output=True, text=True, timeout=60).stdout.strip())
        hs = []
        for frac in (0.1, 0.5, 0.9):
            raw = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{d * frac:.2f}", "-i", path, "-frames:v", "1",
                                  "-vf", "scale=256:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                                 capture_output=True, timeout=120).stdout
            g = Image.open(io.BytesIO(raw)).convert("L")
            hs.append(int(str(imagehash.phash(g)), 16))
        return (d, tuple(hs)), ""
    except Exception as e:  # noqa: BLE001
        return None, f"unreadable: {e.__class__.__name__}"


def fp(args):
    root, rel, ext = args
    p = os.path.join(root, rel)
    return rel, *(vid_fp(p) if ext in VID else img_fp(p))


def main(root, inv, out):
    rows = {r["path"]: r for r in csv.DictReader(open(inv, encoding="utf-8"))}
    todo = [(root, p, r["ext"]) for p, r in rows.items() if r["local"] == "y" and r["ext"] in IMG | VID]
    pending = sorted(p for p, r in rows.items() if r["local"] == "n")
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(fp, todo, chunksize=8))
    ok = [(p, h) for p, h, why in res if h]
    skipped = [(p, why) for p, h, why in res if not h]
    imgs = [(p, h) for p, h in ok if rows[p]["ext"] not in VID]
    vids = [(p, h) for p, h in ok if rows[p]["ext"] in VID]

    parent = {p: p for p, _ in ok}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    for i in range(len(imgs)):
        (pa, (ph_a, dh_a)) = imgs[i]
        for j in range(i + 1, len(imgs)):
            pb, (ph_b, dh_b) = imgs[j]
            if (ph_a ^ ph_b).bit_count() <= P_IMG and (dh_a ^ dh_b).bit_count() <= D_IMG:
                union(pa, pb)
    for i in range(len(vids)):
        pa, (da, ha) = vids[i]
        for j in range(i + 1, len(vids)):
            pb, (db, hb) = vids[j]
            if abs(da - db) <= 1.5 and all((x ^ y).bit_count() <= P_VID for x, y in zip(ha, hb)):
                union(pa, pb)
    groups = defaultdict(list)
    for p, _ in ok:
        groups[find(p)].append(p)
    out_groups = []
    for members in groups.values():
        if len(members) < 2:
            continue
        mem = sorted(({"path": p, "size": int(rows[p]["size"]), "md5": rows[p]["md5"], "ext": rows[p]["ext"],
                       "in_gdrive": int(rows[p]["in_gdrive"])} for p in members), key=lambda m: -m["size"])
        kind = "exact" if len({m["md5"] for m in mem}) == 1 else "visual"
        out_groups.append({"kind": kind, "video": mem[0]["ext"] in VID, "members": mem,
                           "extra_bytes": sum(m["size"] for m in mem[1:])})
    out_groups.sort(key=lambda g: -g["extra_bytes"])
    json.dump({"groups": out_groups, "skipped": skipped, "pending_download": pending,
               "fingerprinted": {"images": len(imgs), "videos": len(vids)}},
              open(os.path.join(out, "photo-groups.json"), "w", encoding="utf-8"), indent=1)
    ex_ = [g for g in out_groups if g["kind"] == "exact"]
    vi_ = [g for g in out_groups if g["kind"] == "visual"]
    print(f"fingerprinted images={len(imgs)} videos={len(vids)} skipped={len(skipped)} pending={len(pending)}")
    print(f"exact-duplicate groups={len(ex_)} extra={sum(g['extra_bytes'] for g in ex_) / 1e9:.2f} GB | "
          f"visual groups={len(vi_)} (videos {sum(g['video'] for g in vi_)}) members={sum(len(g['members']) for g in vi_)}")


def sheets(root, out, per=10, thumb=180):
    import pillow_heif
    pillow_heif.register_heif_opener()
    groups = [g for g in json.load(open(os.path.join(out, "photo-groups.json"), encoding="utf-8"))["groups"]
              if g["kind"] == "visual"]
    os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
    for s in range(0, len(groups), per):
        chunk = groups[s:s + per]
        cols = min(6, max(len(g["members"]) for g in chunk))
        sheet = Image.new("RGB", (cols * (thumb + 8) + 50, len(chunk) * (thumb + 34)), "white")
        d = ImageDraw.Draw(sheet)
        for r, g in enumerate(chunk):
            y = r * (thumb + 34)
            d.text((4, y + thumb // 2), f"G{s + r + 1}{' V' if g['video'] else ''}", fill="black")
            for c, m in enumerate(g["members"][:cols]):
                x = 50 + c * (thumb + 8)
                p = os.path.join(root, m["path"])
                try:
                    if m["ext"] in VID:
                        raw = subprocess.run([FFMPEG, "-v", "error", "-ss", "1", "-i", p, "-frames:v", "1", "-vf",
                                              f"scale={thumb}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                                             capture_output=True, timeout=120).stdout
                        t = Image.open(io.BytesIO(raw)).convert("RGB")
                    else:
                        t = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
                    t.thumbnail((thumb, thumb))
                    sheet.paste(t, (x, y))
                except Exception:  # noqa: BLE001
                    d.text((x, y + 20), "unreadable", fill="red")
                d.text((x, y + thumb + 2), f"{m['size'] // 1024}KB {m['ext']}", fill="black")
                d.text((x, y + thumb + 16), os.path.basename(m["path"])[:28], fill="gray")
        sheet.save(os.path.join(out, "sheets", f"sheet-{s // per + 1:03d}.jpg"), quality=80)
    print(f"{(len(groups) + per - 1) // per} sheets")


if __name__ == "__main__":
    if sys.argv[1] == "--sheets":
        sheets(sys.argv[2], sys.argv[3])
    else:
        main(*sys.argv[1:4])
