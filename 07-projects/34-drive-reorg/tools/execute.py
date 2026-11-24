"""Phase 4: run phase3/proposed-moves.csv in batches, logging every move to drive-moves.csv first.

Per move: source must exist with the expected ID; destination must not exist; manifest row is
written (and flushed to disk) before the move; afterwards the same ID must be at the destination.
Any failed check stops the run after the current batch. Re-running resumes after the last done move.

Usage:
    python -I tools/execute.py --batches 3            # run the next 3 batches, then stop
    python -I tools/execute.py --all --report-every 20
"""
import argparse
import csv
import datetime
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
from rcclient import RC  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
PLAN = os.path.join(ROOT, "phase3", "proposed-moves.csv")
MANIFEST = os.path.join(ROOT, "drive-moves.csv")
RESULTS = os.path.join(ROOT, "drive-moves-results.csv")
MFIELDS = ["batch", "seq", "timestamp", "file_id", "kind", "old_path", "new_path", "orig_path", "step", "reason"]
RFIELDS = ["seq", "batch", "status", "detail", "timestamp", "key"]
# Independent moves of a leaf file/folder out of a parent that stays put; run in parallel, parents pre-created.
# Renames (A/B steps, F-12th, folder-if-empty) stay serial and clear rclone's directory cache after each.
PARALLEL_STEPS = {"C-dup-file", "C-dup-folder", "D-empty", "D-junk", "E-place", "E-icloud",
                  "R-flatten", "R-wrapper-empty", "R-empty", "R-apps", "T-fonts-families", "T-fonts-empty", "T-fonts-unify", "T-fonts-unify-empty", "A-li", "A-unit-folders", "A-unit-files", "A-loose", "A-empty"}  # leaf moves out of parents that stay put


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


class Log:
    def __init__(self, path, fields):
        new = not os.path.exists(path)
        self.fh = open(path, "a", newline="", encoding="utf-8")
        self.w = csv.DictWriter(self.fh, fieldnames=fields)
        self.lock = threading.Lock()  # worker threads share one log
        if new:
            self.w.writeheader()

    def write(self, row):
        with self.lock:
            self.w.writerow(row)
            self.fh.flush()
            os.fsync(self.fh.fileno())


def key(step, orig, dst):
    return f"{step}|{orig}|{dst}"


def load_done(rc):
    """Keys of moves already completed, matched by content so the plan can be regenerated safely.

    Results written before 2026-10-12 21:00 have no key column and their seq numbers were reused across
    re-plans, so each one is paired with the manifest row of the same batch+seq written just before it.
    A manifest row with no paired result (run stopped mid-move) is checked against Drive.
    """
    if not os.path.exists(MANIFEST):
        return set()
    with open(MANIFEST, encoding="utf-8") as fh:
        man = [r for r in csv.DictReader(fh) if r["seq"]]
    res = []
    if os.path.exists(RESULTS):
        with open(RESULTS, encoding="utf-8") as fh:
            res = list(csv.DictReader(fh))
    done, paired = set(), set()
    by_bs = {}
    for i, r in enumerate(man):
        by_bs.setdefault((r["batch"], r["seq"]), []).append(i)
    for r in res:
        if r["status"] not in ("done", "skipped-exists"):
            continue
        if r.get("key"):
            done.add(r["key"])
            continue
        cands = [i for i in by_bs.get((r["batch"], r["seq"]), []) if man[i]["timestamp"] <= r["timestamp"]]
        if cands:
            i = max(cands, key=lambda j: man[j]["timestamp"])
            paired.add(i)
            done.add(key(man[i]["step"], man[i]["orig_path"], man[i]["new_path"]))
    log = Log(RESULTS, RFIELDS)
    for i, r in enumerate(man):
        k = key(r["step"], r["orig_path"], r["new_path"])
        if i in paired or k in done:
            continue
        item = rc.stat(r["new_path"])
        if item and (not r["file_id"] or item.get("ID") == r["file_id"]):
            log.write({"seq": r["seq"], "batch": r["batch"], "status": "done",
                       "detail": "reconciled: found at destination", "timestamp": now(), "key": k})
            done.add(k)
    return done


def run_one(rc, m, manifest, results, batch):
    seq = m["seq"]
    k = key(m["step"], m["orig_path"], m["dst"])
    if m["kind"] == "mkdir":
        if rc.stat(m["dst"]):
            results.write({"seq": seq, "batch": batch, "status": "skipped-exists", "detail": "folder already there",
                           "timestamp": now(), "key": k})
            return None
        manifest.write({"batch": batch, "seq": seq, "timestamp": now(), "file_id": "", "kind": "mkdir",
                        "old_path": "", "new_path": m["dst"], "orig_path": "", "step": m["step"],
                        "reason": m["reason"]})
        rc.mkdir(m["dst"])
        item = rc.stat(m["dst"])
        results.write({"seq": seq, "batch": batch, "status": "done", "detail": f"new id {item and item.get('ID')}",
                       "timestamp": now(), "key": k})
        return None
    src = rc.stat(m["src"])
    if not src:
        there = rc.stat(m["dst"])
        if there and m["id"] and there.get("ID") == m["id"]:
            # moved to its planned place outside this run (e.g. by the font session); nothing to do
            results.write({"seq": seq, "batch": batch, "status": "done",
                           "detail": "already at destination with same ID (moved outside this run)",
                           "timestamp": now(), "key": k})
            return None
        return f"source missing: {m['src']}"
    if m["id"] and src.get("ID") != m["id"]:
        return f"source ID mismatch at {m['src']}: found {src.get('ID')}, expected {m['id']}"
    if rc.stat(m["dst"]):
        return f"destination already exists, not overwriting: {m['dst']}"
    manifest.write({"batch": batch, "seq": seq, "timestamp": now(), "file_id": m["id"], "kind": m["kind"],
                    "old_path": m["src"], "new_path": m["dst"], "orig_path": m["orig_path"], "step": m["step"],
                    "reason": m["reason"]})
    if m["kind"] == "folder-if-empty":
        files = rc.call("operations/list", fs="gdrive:", remote=m["src"], opt={"recurse": True, "filesOnly": True})
        if files.get("list"):
            results.write({"seq": seq, "batch": batch, "status": "skipped-not-empty",
                           "detail": f"{len(files['list'])} files remain; left in place", "timestamp": now(), "key": k})
            return None
    if m["kind"] in ("folder", "folder-if-empty"):
        rc.move_dir(m["src"], m["dst"], clear_cache=m["step"] not in PARALLEL_STEPS)
    else:
        rc.move_file(m["src"], m["dst"])
    after = rc.stat(m["dst"])
    if not after or (m["id"] and after.get("ID") != m["id"]):
        return f"ID not preserved at {m['dst']}: got {after and after.get('ID')}"
    if m["kind"] in ("folder", "folder-if-empty") and rc.stat(m["src"]):
        return f"folder still present at old path after move: {m['src']}"
    results.write({"seq": seq, "batch": batch, "status": "done", "detail": "", "timestamp": now(), "key": k})
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batches", type=int, default=1)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--batch-size", type=int, default=50)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--report-every", type=int, default=1)
    a = ap.parse_args()

    with open(PLAN, encoding="utf-8") as fh:
        plan = list(csv.DictReader(fh))
    for i, m in enumerate(plan, 1):
        m["seq"] = i
    batches = [plan[i:i + a.batch_size] for i in range(0, len(plan), a.batch_size)]
    rc = RC()
    done = load_done(rc)
    manifest, results = Log(MANIFEST, MFIELDS), Log(RESULTS, RFIELDS)
    ran = 0
    try:
        for bno, batch in enumerate(batches, 1):
            todo = [m for m in batch if key(m["step"], m["orig_path"], m["dst"]) not in done]
            if not todo:
                continue
            if not a.all and ran >= a.batches:
                break
            errors, serial, par = [], [], []
            for m in todo:
                (par if m["step"] in PARALLEL_STEPS else serial).append(m)
            attempted = 0
            for m in serial:  # order matters for mkdir/renames/folder moves
                attempted += 1
                try:
                    err = run_one(rc, m, manifest, results, bno)
                except Exception as e:  # noqa: BLE001
                    err = str(e)
                if err:
                    errors.append((m["seq"], err))
                    break
            if par and not errors:
                # Create destination parents level by level: every folder in one level is distinct and its own
                # parent already exists, so parallel workers can never race to create the same Drive folder.
                need = set()
                for m in par:
                    p = os.path.dirname(m["dst"])
                    while p and p not in need:
                        need.add(p)
                        p = os.path.dirname(p)
                for depth in sorted({p.count("/") for p in need}):
                    level = sorted(p for p in need if p.count("/") == depth)

                    def ensure(p):
                        if not rc.stat(p):
                            manifest.write({"batch": bno, "seq": "", "timestamp": now(), "file_id": "",
                                            "kind": "mkdir", "old_path": "", "new_path": p, "orig_path": "",
                                            "step": "auto-parent", "reason": "destination parent"})
                            rc.mkdir(p)
                    with ThreadPoolExecutor(a.workers) as ex:
                        list(ex.map(ensure, level))
                with ThreadPoolExecutor(a.workers) as ex:
                    def job(m):
                        try:
                            return m["seq"], run_one(rc, m, manifest, results, bno)
                        except Exception as e:  # noqa: BLE001
                            return m["seq"], str(e)
                    errors += [(s, e) for s, e in ex.map(job, par) if e]
                attempted += len(par)
            by_seq = {m["seq"]: m for m in todo}
            for s, e in errors:
                em = by_seq.get(s, {})
                results.write({"seq": s, "batch": bno, "status": "error", "detail": e, "timestamp": now(),
                               "key": key(em.get("step", ""), em.get("orig_path", ""), em.get("dst", ""))})
            ran += 1
            ok, skipped = attempted - len(errors), len(todo) - attempted
            if errors or ran % a.report_every == 0 or bno == len(batches):
                print(f"batch {bno}/{len(batches)}: {ok} ok, {len(errors)} errors"
                      + (f", {skipped} not attempted" if skipped else ""), flush=True)
            for s, e in errors:
                print(f"  ERROR seq {s}: {e}", flush=True)
            if errors:
                print("stopping on error", flush=True)
                return 1
    finally:
        rc.close()
    print(f"ran {ran} batch(es)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
