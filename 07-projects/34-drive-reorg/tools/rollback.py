"""Reverse every completed move in drive-moves.csv, newest first, with the same safety checks.

Folders created by the run (mkdir rows) are left in place; nothing is ever deleted. They are
listed at the end so you can remove them by hand if you want.

Usage:
    python -I tools/rollback.py --dry-run     # show what would move back
    python -I tools/rollback.py               # move everything back
    python -I tools/rollback.py --batch 7     # undo one batch only
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from rcclient import RC  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--batch", type=int)
    a = ap.parse_args()
    with open(os.path.join(ROOT, "drive-moves.csv"), encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh)
                if (a.batch is None or int(r["batch"]) == a.batch)]
    # every logged move, including any that ran but then failed a check; we look at where the item is now
    moves = [r for r in rows if r["kind"] != "mkdir"]
    created = [r["new_path"] for r in rows if r["kind"] == "mkdir"]
    moves.sort(key=lambda r: int(r["seq"]), reverse=True)
    print(f"{len(moves)} moves to reverse")
    if a.dry_run:
        for r in moves[:50]:
            print(f"  {r['new_path']}  ->  {r['old_path']}")
        return 0
    rc = RC(port=5573)
    try:
        for r in moves:
            cur = rc.stat(r["new_path"])
            if not cur:
                old = rc.stat(r["old_path"])
                if old and (not r["file_id"] or old.get("ID") == r["file_id"]):
                    continue  # logged but never moved (or already moved back)
            if not cur or (r["file_id"] and cur.get("ID") != r["file_id"]):
                print(f"STOP: {r['new_path']} is not the expected item ({cur and cur.get('ID')})")
                return 1
            if rc.stat(r["old_path"]):
                print(f"STOP: something already at {r['old_path']}; not overwriting")
                return 1
            (rc.move_dir if r["kind"] == "folder" else rc.move_file)(r["new_path"], r["old_path"])
            back = rc.stat(r["old_path"])
            if not back or (r["file_id"] and back.get("ID") != r["file_id"]):
                print(f"STOP: ID check failed after moving back to {r['old_path']}")
                return 1
    finally:
        rc.close()
    print("rollback complete. Folders created by the run (left in place, now possibly empty):")
    for p in reversed(created):
        print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
