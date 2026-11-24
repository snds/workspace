"""Phase 5: prove nothing was lost, only moved.

Compares a fresh inventory (built with build_inventory.py into phase5/) against Phase 1:
  1. file count and total bytes must match exactly
  2. every file ID from Phase 1 must still exist, with the same size and MD5
  3. every completed manifest move must have the same ID at its new path

Usage:
    python -I tools/verify.py phase1/drive-inventory.csv phase5/drive-inventory.csv
"""
import csv
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")


def load(p):
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main(before_p, after_p):
    before, after = load(before_p), load(after_p)
    bf = {r["id"]: r for r in before if r["is_dir"] == "n"}
    af = {r["id"]: r for r in after if r["is_dir"] == "n"}
    by_path = {r["path"]: r["id"] for r in after}
    out = {
        "files_before": len(bf), "files_after": len(af),
        "bytes_before": sum(max(int(r["size"]), 0) for r in bf.values()),
        "bytes_after": sum(max(int(r["size"]), 0) for r in af.values()),
    }
    missing = [bf[i]["path"] for i in bf if i not in af]
    new = [af[i]["path"] for i in af if i not in bf]
    changed = [bf[i]["path"] for i in bf if i in af and
               (bf[i]["size"] != af[i]["size"] or bf[i]["md5"] != af[i]["md5"])]

    # Check every logged move against the live tree (seq numbers were reused across re-plans, so the
    # results log is not used here). For each item, its LAST logged destination must hold the same ID.
    with open(os.path.join(ROOT, "drive-moves.csv"), encoding="utf-8") as fh:
        man = [r for r in csv.DictReader(fh) if r["kind"] != "mkdir" and r["file_id"]]
    last = {}
    for r in sorted(man, key=lambda r: r["timestamp"]):
        last[r["file_id"]] = r
    path_of = {r["id"]: r["path"] for r in after}
    not_landed, moved_elsewhere, never_moved = [], [], []
    for fid, r in last.items():
        here = path_of.get(fid)
        if here == r["new_path"]:
            continue
        if here is None:
            not_landed.append((r["new_path"], fid, None))
        elif here == r["old_path"]:
            never_moved.append((r["old_path"], fid))  # logged, then pre-check or move failed; still in place
        else:
            moved_elsewhere.append((r["new_path"], fid, here))  # e.g. moved again by another session
    out.update({"missing_ids": len(missing), "new_ids": len(new), "content_changed": len(changed),
                "manifest_items_checked": len(last), "manifest_not_landed": len(not_landed),
                "logged_but_still_at_old_path": len(never_moved), "moved_again_elsewhere": len(moved_elsewhere),
                "PASS": (out["files_before"] == out["files_after"] and out["bytes_before"] == out["bytes_after"]
                         and not missing and not changed and not not_landed)})
    print(json.dumps(out, indent=1))
    detail = {"missing": missing[:200], "new": new[:200], "changed": changed[:200], "not_landed": not_landed[:200],
              "never_moved": never_moved[:200], "moved_elsewhere": moved_elsewhere[:500]}
    with open(os.path.join(ROOT, "phase5", "verify-detail.json"), "w", encoding="utf-8") as fh:
        json.dump(detail, fh, indent=1)
    return 0 if out["PASS"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
