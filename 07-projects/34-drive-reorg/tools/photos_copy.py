"""Copy planned iCloud photos into Google Drive with per-file MD5 verification. Copies only.

Per item: destination must be empty (never overwrite) -> log 'started' -> server upload via rclone rcd
-> Google's MD5 must equal the local MD5 -> log 'verified'. Destination folders are created first, one
level at a time, so parallel workers never race to create the same Drive folder. Resumable.

Usage:
    python -I tools/photos_copy.py <root> icloud/photos/photos-copy-plan.csv icloud/photos/photos-copies.csv
"""
import csv
import datetime
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
from rcclient import RC  # noqa: E402


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def main(root, plan_path, log_path, workers=8):
    plan = list(csv.DictReader(open(plan_path, encoding="utf-8")))
    done = set()
    if os.path.exists(log_path):
        done = {r["dst"] for r in csv.DictReader(open(log_path, encoding="utf-8")) if r["status"] == "verified"}
    todo = [m for m in plan if m["dst"] not in done]
    new = not os.path.exists(log_path)
    fh = open(log_path, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(fh, fieldnames=["timestamp", "src", "dst", "md5", "status", "detail"])
    if new:
        w.writeheader()
    lock = threading.Lock()

    def log(**row):
        with lock:
            w.writerow({"timestamp": now(), **row})
            fh.flush()

    rc = RC(port=5574)
    try:
        need = set()
        for m in todo:
            p = os.path.dirname(m["dst"])
            while p and p not in need:
                need.add(p)
                p = os.path.dirname(p)
        for depth in sorted({p.count("/") for p in need}):
            for p in sorted(x for x in need if x.count("/") == depth):
                if not rc.stat(p):
                    rc.mkdir(p)

        def one(m):
            if rc.stat(m["dst"]):
                return f"destination exists, not overwriting: {m['dst']}"
            log(src=m["src"], dst=m["dst"], md5=m["md5"], status="started", detail="")
            rc.call("operations/copyfile", srcFs=root, srcRemote=m["src"], dstFs="gdrive:", dstRemote=m["dst"])
            it = rc.call("operations/stat", fs="gdrive:", remote=m["dst"],
                         opt={"showHash": True, "noModTime": True}).get("item") or {}
            got = (it.get("Hashes") or {}).get("md5", "")
            if got != m["md5"]:
                log(src=m["src"], dst=m["dst"], md5=got, status="FAILED", detail="md5 mismatch")
                return f"md5 mismatch at {m['dst']}: {got} != {m['md5']}"
            log(src=m["src"], dst=m["dst"], md5=got, status="verified", detail=it.get("ID", ""))
            return None

        errors, n = [], 0
        with ThreadPoolExecutor(workers) as ex:
            def safe(m):
                try:
                    return one(m)
                except Exception as e:  # noqa: BLE001
                    log(src=m["src"], dst=m["dst"], md5="", status="FAILED", detail=str(e)[:300])
                    return f"{m['dst']}: {e}"
            for err in ex.map(safe, todo):
                n += 1
                if err:
                    errors.append(err)
                if n % 250 == 0:
                    print(f"{n}/{len(todo)} processed, {len(errors)} errors", flush=True)
        print(f"done: {n - len(errors)} verified this run, {len(errors)} errors, {len(done)} already done earlier")
        for e in errors[:20]:
            print("  ERROR", e)
        return 1 if errors else 0
    finally:
        rc.close()


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
