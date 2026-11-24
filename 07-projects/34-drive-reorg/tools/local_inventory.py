"""Read-only inventory of a locally synced cloud folder (iCloud Drive / iCloud Photos on Windows).

Only files already on disk are hashed. Cloud-only placeholders are listed but never opened,
so running this never forces a download. Re-run after downloads finish to fill in the rest.
Each hashed file is also looked up in the Google Drive inventory by MD5 + size.

Usage:
    python -I tools/local_inventory.py <root> <out.csv> [gdrive-inventory.csv]
"""
import csv
import hashlib
import os
import sys
from datetime import datetime, timezone

RECALL, OFFLINE, PINNED = 0x400000, 0x1000, 0x80000


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(root, out, gdrive_inv=None):
    gd = {}
    if gdrive_inv:
        with open(gdrive_inv, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["is_dir"] == "n" and r["md5"]:
                    gd.setdefault((r["md5"], r["size"]), []).append(r["path"])
    rows = []
    for dp, _, fns in os.walk(root):
        for f in fns:
            p = os.path.join(dp, f)
            try:
                st = os.stat(p, follow_symlinks=False)
            except OSError:
                continue
            a = st.st_file_attributes
            local = not (a & (RECALL | OFFLINE))
            h = ""
            if local:
                try:
                    h = md5(p)
                except OSError:
                    local = False
            # empty files all share one checksum, so they never count as a match
            hits = gd.get((h, str(st.st_size)), []) if h and st.st_size > 0 else []
            rows.append({
                "path": os.path.relpath(p, root).replace("\\", "/"),
                "name": f, "ext": os.path.splitext(f)[1].lower(), "size": st.st_size,
                "modified": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(timespec="seconds"),
                "local": "y" if local else "n", "pinned": "y" if a & PINNED else "n", "md5": h,
                "in_gdrive": len(hits), "gdrive_path": hits[0] if hits else "",
            })
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    hashed = [r for r in rows if r["md5"]]
    print(f"files={len(rows)} bytes={sum(r['size'] for r in rows)} hashed={len(hashed)} "
          f"pending_download={len(rows) - len(hashed)} already_in_gdrive={sum(1 for r in hashed if r['in_gdrive'])}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
