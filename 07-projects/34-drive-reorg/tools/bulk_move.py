"""Run a CSV of independent file moves (columns: src, dst, id, reason) with the reorg's guarantees.

Source ID checked, never overwrite, logged to drive-moves.csv before each move, same ID confirmed at
the destination (execute.run_one). Parents are created one depth level at a time, then moves run in
parallel. Resumable: moves already logged as done are skipped. Undo: tools/rollback.py.

Usage:
    python -I tools/bulk_move.py <plan.csv> <step-name> [workers]
"""
import csv
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import execute  # noqa: E402
from rcclient import RC  # noqa: E402


def main(plan_path, step, workers=12):
    workers = int(workers)
    plan = list(csv.DictReader(open(plan_path, encoding="utf-8")))
    man, res = execute.Log(execute.MANIFEST, execute.MFIELDS), execute.Log(execute.RESULTS, execute.RFIELDS)
    rc = RC(port=5576)
    try:
        done = execute.load_done(rc)
        todo = [r for r in plan if execute.key(step, r["src"], r["dst"]) not in done]
        need = set()
        for r in todo:
            p = os.path.dirname(r["dst"])
            while p and p not in need:
                need.add(p)
                p = os.path.dirname(p)
        for depth in sorted({p.count("/") for p in need}):
            level = sorted(p for p in need if p.count("/") == depth)
            with ThreadPoolExecutor(workers) as ex:
                list(ex.map(lambda p: rc.stat(p) or rc.mkdir(p), level))

        def one(n_r):
            n, r = n_r
            m = {"seq": f"{step}-{n}", "step": step, "orig_path": r["src"], "src": r["src"], "dst": r["dst"],
                 "kind": r.get("kind") or "file", "id": r["id"], "reason": r.get("reason", "")[:120]}
            try:
                return execute.run_one(rc, m, man, res, step)
            except Exception as e:  # noqa: BLE001
                return f"{r['src']}: {e}"
        errs, n = [], 0
        with ThreadPoolExecutor(int(workers)) as ex:
            for e in ex.map(one, enumerate(todo, 1)):
                n += 1
                if e:
                    errs.append(e)
                if n % 500 == 0:
                    print(f"{n}/{len(todo)} done, {len(errs)} errors", flush=True)
        print(f"moved {len(todo) - len(errs)} of {len(todo)} (skipped {len(plan) - len(todo)} already done); errors {len(errs)}")
        for e in errs[:20]:
            print("  ERROR", e)
        return 1 if errs else 0
    finally:
        rc.close()


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
