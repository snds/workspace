"""Copy files from the local iCloud Drive folder into Google Drive per icloud/icloud-copy-plan.csv.

Copies only; the iCloud originals are never touched. Per file: the destination must not exist
(never overwrite), the copy is logged to icloud/icloud-copies.csv before it runs, and afterwards
Google's MD5 for the new file must equal the local MD5. Any failure stops the run.

Usage:
    python -I tools/icloud_copy.py "C:\\Users\\SNDS\\iCloudDrive" icloud/icloud-copy-plan.csv
"""
import csv
import datetime
import os
import subprocess
import sys

RCLONE = os.environ.get("RCLONE_EXE", "rclone")
LOG = os.path.join(os.path.dirname(__file__), "..", "icloud", "icloud-copies.csv")


def rc(*args):
    return subprocess.run([RCLONE, *args], capture_output=True, text=True, encoding="utf-8")


def remote_md5(path):
    r = rc("lsjson", "--hash", "--files-only", "--no-modtime", f"gdrive:{path}")
    if r.returncode != 0:
        return None
    import json
    items = json.loads(r.stdout or "[]")
    return (items[0].get("Hashes") or {}).get("md5") if items else None


def exists(path):
    """True if anything (file or folder) is at path. --stat errors when nothing is there."""
    return rc("lsjson", "--stat", "--no-modtime", f"gdrive:{path}").returncode == 0


def main(root, plan_path):
    plan = list(csv.DictReader(open(plan_path, encoding="utf-8")))
    done = set()
    new = not os.path.exists(LOG)
    if not new:
        done = {r["dst"] for r in csv.DictReader(open(LOG, encoding="utf-8")) if r["status"] == "verified"}
    fh = open(LOG, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(fh, fieldnames=["timestamp", "src", "dst", "md5", "status"])
    if new:
        w.writeheader()
    ok = 0
    for m in plan:
        if m["dst"] in done:
            continue
        if exists(m["dst"]):
            print(f"STOP: destination exists, not overwriting: {m['dst']}")
            return 1
        ts = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        w.writerow({"timestamp": ts, "src": m["src"], "dst": m["dst"], "md5": m["md5"], "status": "started"})
        fh.flush()
        r = rc("copyto", os.path.join(root, m["src"]), f"gdrive:{m['dst']}", "--ignore-existing")
        got = remote_md5(m["dst"])
        status = "verified" if r.returncode == 0 and got == m["md5"] else "FAILED"
        w.writerow({"timestamp": ts, "src": m["src"], "dst": m["dst"], "md5": got or "", "status": status})
        fh.flush()
        if status != "verified":
            print(f"STOP: {m['src']} -> {m['dst']}: rclone exit {r.returncode}, md5 {got} != {m['md5']}\n{r.stderr[-400:]}")
            return 1
        ok += 1
        if ok % 10 == 0:
            print(f"{ok} copied and verified", flush=True)
    print(f"done: {ok} copied and verified this run; {len(done)} were already done")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
