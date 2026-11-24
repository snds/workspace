"""Move verified-copied originals out of the local iCloud Photos folder into a plain local folder.

Only items whose Google Drive copy is logged 'verified' are moved. Per item: destination must not
exist; the move is logged before it runs; afterwards the file at the destination must have the same
MD5 and size as the original. Any failure stops the run. Undo: --undo moves everything back.

Note for Sean: iCloud for Windows treats a file leaving the iCloud Photos folder as a deletion, so
iCloud removes it from the Photos library (Recently Deleted keeps it 30 days).

Usage:
    python -I tools/photos_move_out.py <icloud-root> <dest-root> icloud/photos/photos-copies.csv [--limit N] [--undo]
"""
import csv
import datetime
import hashlib
import os
import shutil
import sys

LOG = os.path.join(os.path.dirname(__file__), "..", "icloud", "photos", "photos-moved-out.csv")


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def main(root, dest, copies, limit=None, undo=False):
    if undo:
        rows = [r for r in csv.DictReader(open(LOG, encoding="utf-8")) if r["status"] == "verified"]
        for r in reversed(rows):
            a, b = os.path.join(dest, r["src"]), os.path.join(root, r["src"])
            if os.path.exists(b):
                print("STOP: something already at", b)
                return 1
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.move(a, b)
        print(f"moved back {len(rows)}")
        return 0
    items = {r["src"]: r["md5"] for r in csv.DictReader(open(copies, encoding="utf-8")) if r["status"] == "verified"}
    done = set()
    new = not os.path.exists(LOG)
    if not new:
        done = {r["src"] for r in csv.DictReader(open(LOG, encoding="utf-8")) if r["status"] == "verified"}
    fh = open(LOG, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(fh, fieldnames=["timestamp", "src", "dst", "md5", "status"])
    if new:
        w.writeheader()
    n = 0
    for rel, want in items.items():
        if rel in done:
            continue
        if limit is not None and n >= limit:
            break
        a, b = os.path.join(root, rel), os.path.join(dest, rel)
        if not os.path.exists(a):
            print("STOP: original missing:", a)
            return 1
        if os.path.exists(b):
            print("STOP: destination exists, not overwriting:", b)
            return 1
        size = os.path.getsize(a)
        w.writerow({"timestamp": now(), "src": rel, "dst": b, "md5": want, "status": "started"})
        fh.flush()
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.move(a, b)
        got = md5(b)
        ok = got == want and os.path.getsize(b) == size
        w.writerow({"timestamp": now(), "src": rel, "dst": b, "md5": got, "status": "verified" if ok else "FAILED"})
        fh.flush()
        if not ok:
            print(f"STOP: checksum/size mismatch after move: {b}")
            return 1
        n += 1
        if n % 500 == 0:
            print(f"{n} moved and verified", flush=True)
    print(f"done: {n} moved and verified this run; {len(done)} earlier")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    lim = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    sys.exit(main(args[0], args[1], args[2], lim, "--undo" in args))
