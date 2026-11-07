#!/usr/bin/env python3
"""Named allowances past a limit (graceful growth, G5; proposal 2026-11-07).

Every limit stays. When one item needs to sit past it, a line in
02-shared-references/limit-allowances.jsonl grants that item, and only that item, room past the
limit, with a reason, who allowed it, the date, and when to look again:

    {"limit": "trigger-overlap", "item": "rbac", "granted": 4000,
     "reason": "backend and security both own access control", "by": "sean",
     "date": "2026-11-07", "review_by": "2027-02-07"}

`granted` is in the limit's own unit (tokens, bytes, a count). A check reads the lines for its
limit with `for_limit()`. A line past its `review_by` still counts, and `stale()` lists it so the
session card can say it's due a look: an allowance never lapses silently into a failure.

Signed gate overrides (gate_override.py) stay separate: they cover safety gates and need Sean's
typed word. This file covers growth limits only.

  python3 09-tools/limit_allowances.py            # list every allowance; stale ones flagged
  python3 09-tools/limit_allowances.py --check    # validate the file (CI)
  python3 09-tools/limit_allowances.py --self-test
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "02-shared-references" / "limit-allowances.jsonl"
FIELDS = ("limit", "item", "granted", "reason", "by", "date", "review_by")


def load(path: Path = FILE) -> tuple[list[dict], list[str]]:
    """Every allowance line, and every problem with the file (line number first)."""
    rows: list[dict] = []
    problems: list[str] = []
    if not path.exists():
        return rows, problems
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append(f"line {n}: not JSON ({e.msg})")
            continue
        missing = [f for f in FIELDS if f not in row or row[f] in ("", None)]
        if missing:
            problems.append(f"line {n}: missing {', '.join(missing)}")
            continue
        if not isinstance(row["granted"], (int, float)) or row["granted"] <= 0:
            problems.append(f"line {n}: granted must be a positive number")
            continue
        for f in ("date", "review_by"):
            try:
                dt.date.fromisoformat(str(row[f]))
            except ValueError:
                problems.append(f"line {n}: {f} is not a date (YYYY-MM-DD)")
                break
        else:
            row["_line"] = n
            rows.append(row)
    return rows, problems


def for_limit(limit: str, path: Path = FILE) -> dict[str, dict]:
    """The allowances for one limit, by item (lowercased). A later line for the same item wins."""
    rows, _ = load(path)
    return {str(r["item"]).lower().strip(): r for r in rows if r["limit"] == limit}


def stale(today: dt.date | None = None, path: Path = FILE) -> list[dict]:
    """Allowances past their review date: still counted, but due a look."""
    today = today or dt.date.today()
    rows, _ = load(path)
    return [r for r in rows if dt.date.fromisoformat(str(r["review_by"])) < today]


def self_test() -> int:
    failures = []

    def expect(name: str, ok: bool) -> None:
        if not ok:
            failures.append(name)

    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "a.jsonl"
        good = {"limit": "trigger-overlap", "item": "RBAC", "granted": 4000, "reason": "r",
                "by": "sean", "date": "2026-11-07", "review_by": "2027-02-07"}
        p.write_text("# comment\n" + json.dumps(good) + "\n"
                     + json.dumps({**good, "item": "x", "granted": 0}) + "\n"
                     + json.dumps({**good, "item": "y", "review_by": "soon"}) + "\nnot json\n",
                     encoding="utf-8")
        rows, problems = load(p)
        expect("a good line loads", len(rows) == 1)
        expect("a zero grant, a bad date and bad JSON are each a problem", len(problems) == 3)
        expect("for_limit keys by lowercased item", "rbac" in for_limit("trigger-overlap", p))
        expect("another limit sees nothing", for_limit("baton-size", p) == {})
        expect("past its review date it's stale, and still counted",
               len(stale(dt.date(2027, 3, 1), p)) == 1 and "rbac" in for_limit("trigger-overlap", p))
        expect("no file means no allowances", load(Path(td) / "none.jsonl") == ([], []))
    if failures:
        print("limit_allowances self-test: FAIL — " + "; ".join(failures))
        return 1
    print("limit_allowances self-test: ok")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="validate the file; exit 1 on a problem")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    rows, problems = load()
    if args.check:
        for p in problems:
            print(f"✗ {FILE.relative_to(ROOT)} {p}")
        print(f"limit allowances: {len(rows)} line(s), {len(problems)} problem(s)")
        return 1 if problems else 0
    due = {r["_line"] for r in stale()}
    for r in rows:
        flag = "  (due a look)" if r["_line"] in due else ""
        print(f"{r['limit']:<18} {r['item']:<28} +{r['granted']}  {r['reason']} — {r['by']}, {r['date']}{flag}")
    for p in problems:
        print(f"✗ {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
