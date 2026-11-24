"""Execute fonts-sort-plan.csv: move every Unsorted font to its family folder or to 99-Review.

Same guarantees as the main reorg (execute.run_one): source ID checked, no overwrite, logged to
drive-moves.csv before the move, same ID confirmed at the destination. Parents are created one depth
level at a time, then file moves run in parallel. The emptied Unsorted folder is staged last, only if
no files remain in it. Undo with tools/rollback.py (step I-fonts-sort).

Usage:
    python -I tools/fonts_move.py fonts-sort-plan.csv fonts-unsorted-ids.json
"""
import csv
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
import execute  # noqa: E402
from rcclient import RC  # noqa: E402

SRC = "04-Creative/05-Fonts/Unsorted"


def main(plan_path, ids_path, workers=12):
    plan = list(csv.DictReader(open(plan_path, encoding="utf-8")))
    ids = {x["Path"]: x["ID"] for x in json.load(open(ids_path, encoding="utf-8"))}
    man, res = execute.Log(execute.MANIFEST, execute.MFIELDS), execute.Log(execute.RESULTS, execute.RFIELDS)
    rc = RC(port=5575)
    try:
        need = set()
        for r in plan:
            p = os.path.dirname(r["dst"])
            while p and p not in need:
                need.add(p)
                p = os.path.dirname(p)
        for depth in sorted({p.count("/") for p in need}):
            level = sorted(p for p in need if p.count("/") == depth)

            def ensure(p):
                if not rc.stat(p):
                    rc.mkdir(p)
            with ThreadPoolExecutor(workers) as ex:
                list(ex.map(ensure, level))

        def one(n_r):
            n, r = n_r
            m = {"seq": f"i-{n}", "step": "I-fonts-sort", "orig_path": f"{SRC}/{r['src']}", "src": f"{SRC}/{r['src']}",
                 "dst": r["dst"], "kind": "file", "id": ids[r["src"]], "reason": r["action"][:120]}
            try:
                return execute.run_one(rc, m, man, res, "I")
            except Exception as e:  # noqa: BLE001
                return f"{r['src']}: {e}"
        with ThreadPoolExecutor(workers) as ex:
            errs = [e for e in ex.map(one, enumerate(plan, 1)) if e]
        print(f"moved {len(plan) - len(errs)} of {len(plan)}; errors {len(errs)}")
        for e in errs[:20]:
            print("  ERROR", e)
        if not errs:
            m = {"seq": "i-final", "step": "I-fonts-sort", "orig_path": SRC, "src": SRC,
                 "dst": f"99-Review/Empty-or-Junk/{SRC}", "kind": "folder-if-empty", "id": "",
                 "reason": "emptied after sorting"}
            print("Unsorted folder:", execute.run_one(rc, m, man, res, "I") or "staged (or left: see results log)")
        return 1 if errs else 0
    finally:
        rc.close()


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
