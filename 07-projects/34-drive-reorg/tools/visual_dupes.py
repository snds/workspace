"""Find visually duplicate images in the local trek-cache (read-only; never touches Drive).

Two perceptual fingerprints per image: pHash (survives resize/recompress/format change) and
dHash (gradient structure). A pair is a candidate only when BOTH are close, which keeps
false matches low. Flat images (near-solid colour) are skipped; they all look alike to hashes.

Usage:
    .venv/Scripts/python -I tools/visual_dupes.py trek-cache phase1/drive-inventory.csv phase2/visual
"""
import csv
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import imagehash
from PIL import Image, ImageDraw, ImageOps, ImageStat

Image.MAX_IMAGE_PIXELS = None
P_MAX, D_MAX = 10, 12  # hamming thresholds on 64-bit hashes


def fingerprint(path):
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
        with Image.open(path) as im:
            im.seek(0)
            w, h = im.size
            g = ImageOps.exif_transpose(im).convert("L")
            g.thumbnail((512, 512))
            if ImageStat.Stat(g).stddev[0] < 6:
                return path, None, (w, h), "flat"
            return path, (int(str(imagehash.phash(g)), 16), int(str(imagehash.dhash(g)), 16)), (w, h), ""
    except Exception as e:  # noqa: BLE001
        return path, None, None, f"unreadable: {e.__class__.__name__}"


def main(cache, inv, out):
    os.makedirs(out, exist_ok=True)
    meta = {}
    with open(inv, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            meta[r["path"]] = r
    files = [os.path.join(dp, f) for dp, _, fs in os.walk(cache) for f in fs]
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(fingerprint, files, chunksize=16))
    rel = lambda p: os.path.relpath(p, cache).replace("\\", "/")
    ok = [(rel(p), h, wh) for p, h, wh, why in res if h]
    skipped = [(rel(p), why) for p, h, wh, why in res if not h]

    parent = list(range(len(ok)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    pairs = []
    for i in range(len(ok)):
        pi, di = ok[i][1]
        for j in range(i + 1, len(ok)):
            pj, dj = ok[j][1]
            dp = (pi ^ pj).bit_count()
            if dp <= P_MAX:
                dd = (di ^ dj).bit_count()
                if dd <= D_MAX:
                    pairs.append((i, j, dp, dd))
                    parent[find(i)] = find(j)
    groups = defaultdict(list)
    for i in {x for p in pairs for x in p[:2]}:
        groups[find(i)].append(i)
    worst = defaultdict(int)
    for i, j, dp, dd in pairs:
        worst[find(i)] = max(worst[find(i)], dp)

    out_groups = []
    for root, idx in groups.items():
        mem = []
        for i in idx:
            p, _, (w, h) = ok[i]
            m = meta.get(p, {})
            mem.append({"path": p, "w": w, "h": h, "pixels": w * h, "size": int(m.get("size", 0) or 0),
                        "md5": m.get("md5", ""), "id": m.get("id", ""), "modified": m.get("modified", "")[:10]})
        mem.sort(key=lambda x: (-x["pixels"], -x["size"]))
        out_groups.append({"members": mem, "max_phash_dist": worst[root],
                           "exact_only": len({x["md5"] for x in mem}) == 1,
                           "folders": sorted({os.path.dirname(x["path"]) for x in mem})})
    out_groups.sort(key=lambda g: (g["exact_only"], -sum(x["size"] for x in g["members"][1:])))
    with open(os.path.join(out, "visual-groups.json"), "w", encoding="utf-8") as fh:
        json.dump({"groups": out_groups, "skipped": skipped, "hashed": len(ok)}, fh, indent=1)
    print(f"hashed={len(ok)} skipped={len(skipped)} groups={len(out_groups)} "
          f"exact_only={sum(g['exact_only'] for g in out_groups)} "
          f"visual={sum(not g['exact_only'] for g in out_groups)} "
          f"members_in_visual={sum(len(g['members']) for g in out_groups if not g['exact_only'])}")


def sheets(cache, out, per_sheet=10, thumb=200):
    """Contact sheets: one row per group, largest image first, labelled with size and folder."""
    src = os.path.join(out, "visual-groups-filtered.json")
    with open(src if os.path.exists(src) else os.path.join(out, "visual-groups.json"), encoding="utf-8") as fh:
        groups = [g for g in json.load(fh)["groups"] if not g["exact_only"]]
    import pillow_heif
    pillow_heif.register_heif_opener()
    os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
    for s in range(0, len(groups), per_sheet):
        chunk = groups[s:s + per_sheet]
        cols = min(6, max(len(g["members"]) for g in chunk))
        sheet = Image.new("RGB", (cols * (thumb + 10) + 60, len(chunk) * (thumb + 46)), "white")
        d = ImageDraw.Draw(sheet)
        for r, g in enumerate(chunk):
            y = r * (thumb + 46)
            d.text((4, y + thumb // 2), f"G{s + r + 1}", fill="black")
            for c, m in enumerate(g["members"][:cols]):
                x = 60 + c * (thumb + 10)
                try:
                    with Image.open(os.path.join(cache, m["path"])) as im:
                        im.seek(0)
                        t = ImageOps.exif_transpose(im).convert("RGB")
                        t.thumbnail((thumb, thumb))
                        sheet.paste(t, (x, y))
                except Exception:  # noqa: BLE001
                    d.text((x, y + 20), "unreadable", fill="red")
                d.text((x, y + thumb + 2), f"{m['w']}x{m['h']} {m['size'] // 1024}KB", fill="black")
                d.text((x, y + thumb + 16), m["path"].split("/")[-2][:30], fill="gray")
                d.text((x, y + thumb + 30), m["path"].split("/")[-1][:30], fill="gray")
        sheet.save(os.path.join(out, "sheets", f"sheet-{s // per_sheet + 1:03d}.png"))
    print(f"{(len(groups) + per_sheet - 1) // per_sheet} sheets")


if __name__ == "__main__":
    if sys.argv[1] == "--sheets":
        sheets(sys.argv[2], sys.argv[3])
    else:
        main(sys.argv[1], sys.argv[2], sys.argv[3])
