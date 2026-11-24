"""Build drive-inventory.csv and drive-folders.csv from `rclone lsjson -R --hash --metadata` output.

Read-only. Usage:
    python -I tools/build_inventory.py phase1/drive-raw.json phase1
"""
import csv
import json
import os
import sys
from collections import defaultdict

ME = "hello@snds.design"


def share_summary(perms_json):
    """Return (shared_flag, summary) from rclone's permissions metadata string."""
    if not perms_json:
        return "n", ""
    try:
        perms = json.loads(perms_json)
    except ValueError:
        return "?", "unparsed"
    others = []
    for p in perms:
        if p.get("type") == "user" and p.get("emailAddress") == ME:
            continue
        who = p.get("emailAddress") or p.get("domain") or p.get("type")
        others.append(f"{p.get('type')}:{who}:{p.get('role')}")
    return ("y" if others else "n"), ";".join(sorted(others))


def main(raw_path, out_dir):
    with open(raw_path, encoding="utf-8") as fh:
        items = json.load(fh)

    dir_ids = {"": "root"}
    for it in items:
        if it["IsDir"]:
            dir_ids[it["Path"]] = it.get("ID", "")

    rows = []
    folders = defaultdict(lambda: {"children": 0, "files": 0, "bytes": 0})
    for it in items:
        path = it["Path"]
        parent = os.path.dirname(path.replace("\\", "/"))
        md = it.get("Metadata") or {}
        shared, share = share_summary(md.get("permissions"))
        mime = it.get("MimeType", "")
        size = it.get("Size", -1)
        # rclone lists Google Docs/Sheets/Slides under their export format with size -1 and no hash
        gnative = mime.startswith("application/vnd.google-apps") or (not it["IsDir"] and size == -1 and not it.get("Hashes"))
        rows.append({
            "id": it.get("ID", ""),
            "path": path,
            "name": it["Name"],
            "ext": "" if it["IsDir"] else os.path.splitext(it["Name"])[1].lower(),
            "is_dir": "y" if it["IsDir"] else "n",
            "mime": mime,
            "google_native": "y" if gnative else "n",
            "size": size,
            "md5": "" if gnative else (it.get("Hashes") or {}).get("md5", ""),
            "created": md.get("btime", ""),
            "modified": it.get("ModTime", ""),
            "owner": md.get("owner", ""),
            "shared": shared,
            "share_with": share,
            "parent_id": dir_ids.get(parent, ""),
            "depth": path.count("/") + 1,
        })
        folders[parent]["children"] += 1
        if not it["IsDir"]:
            # roll file size and count up every ancestor
            p = parent
            while True:
                folders[p]["files"] += 1
                folders[p]["bytes"] += max(size, 0)
                if not p:
                    break
                p = os.path.dirname(p)

    fields = list(rows[0].keys())
    with open(os.path.join(out_dir, "drive-inventory.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    by_path = {r["path"]: r for r in rows}
    with open(os.path.join(out_dir, "drive-folders.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "path", "depth", "child_count", "files_recursive", "bytes_recursive", "shared", "share_with"])
        for p in sorted(dir_ids):
            st = folders.get(p, {"children": 0, "files": 0, "bytes": 0})
            r = by_path.get(p, {})
            w.writerow([dir_ids[p], p or "(My Drive)", p.count("/") + 1 if p else 0,
                        st["children"], st["files"], st["bytes"], r.get("shared", ""), r.get("share_with", "")])

    files = [r for r in rows if r["is_dir"] == "n"]
    print(f"items={len(rows)} files={len(files)} folders={len(dir_ids) - 1} "
          f"bytes={sum(max(r['size'], 0) for r in files)} "
          f"gnative={sum(1 for r in files if r['google_native'] == 'y')} "
          f"not_mine={sum(1 for r in rows if r['owner'] and r['owner'] != ME)} "
          f"shared={sum(1 for r in rows if r['shared'] == 'y')}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
