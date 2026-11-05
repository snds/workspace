#!/usr/bin/env python3
"""change-ledger.py — the change evaluator's ledger: guess, test, verdict (Synapse plan 16).

A self-improving workspace has to check that its own changes helped. Every change self-improve
makes (a route, rule, skill, check or knowledge entry) records the guess it was made on, a test
that proves the guess, and a window. When the window ends, `check` runs the test and appends a
verdict. A regressed change becomes a proposal for Sean, never an automatic revert.

Log: `06-context/change-ledger.jsonl`, append-only, one JSON object per line; unknown keys fail.

  change row
    kind      "change"
    id        slug naming the change (a-z, 0-9, '-'), unique in the log
    ts        ISO-8601 UTC, stamped by `add`
    ref       the change: a commit SHA, or a clone-visible repo path
    class     route | detector | knowledge | spoke | hub | rule | preference | other
    guess     the self-improve decision rule, word for word ("If I add X, the next cold agent …")
    test      one of:
                {"type": "route",  "utterance": str, "expect": [skill, …], "forbid": [skill, …]}
                {"type": "check",  "tool": "09-tools/<name>.py", "args": [str, …]}
                {"type": "repeat", "pattern": <rule-of-three slug>}
                {"type": "none"}   (only Sean can close it; `check` never reaches holds)
    window_days   days until the verdict is due (default 14)
    surface, family, device   stamped like rule_of_three.py rows
    note      optional, one line (<= 200 chars)

  verdict row
    kind      "verdict"
    id        the change's id
    ts        ISO-8601 UTC
    verdict   holds | probation | regressed | dead
    evidence  one line: what the test saw
    by        "check" (this tool) or "sean" (a manual verdict)
    surface, family, device

Tests (the cheap, no-agent ones from plan 16 §3; cost and dead wait on loaded-skill telemetry):
  route   holds when every `expect` skill loads, in the given order, and no `forbid` skill loads
  check   holds when the named 09-tools script exits 0 (timeout 120 s)
  repeat  holds when the rule-of-three log has no row for the pattern after the change's ts
  A test that can't run gives probation. A failed test gives regressed. A second probation is
  reported as needing Sean.

Due: a change with no closing verdict (holds, regressed, dead) whose window has passed since its
own ts, or since its latest probation.

Usage:
  python3 09-tools/change-ledger.py add --id <slug> --ref <sha-or-path> --class <class> \\
      --guess "<sentence>" --test '<json>' [--window-days N] [--note <text>] [--print]
  python3 09-tools/change-ledger.py list [--open]
  python3 09-tools/change-ledger.py due [--json]
  python3 09-tools/change-ledger.py check [--due | --id <slug>] [--write] [--json]
  python3 09-tools/change-ledger.py verdict --id <slug> --verdict <v> --evidence "<line>"   (Sean's)
  python3 09-tools/change-ledger.py validate [--json]
  python3 09-tools/change-ledger.py --self-test

Exit: 0 ok · 1 a row refused, a validate failure, or a regressed verdict from check · 2 usage.
Stdlib only. Vault only: rows hold vault paths, SHAs and skill names, never employer substance.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
LOG_REL = "06-context/change-ledger.jsonl"

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
SHA = re.compile(r"^[0-9a-f]{7,40}$")
CLASSES = {"route", "detector", "knowledge", "spoke", "hub", "rule", "preference", "other"}
VERDICTS = {"holds", "probation", "regressed", "dead"}
CLOSING = {"holds", "regressed", "dead"}
TEST_KEYS = {
    "route": ({"type", "utterance", "expect"}, {"forbid"}),
    "check": ({"type", "tool"}, {"args"}),
    "repeat": ({"type", "pattern"}, set()),
    "none": ({"type"}, set()),
}
CHANGE_KEYS = ({"kind", "id", "ts", "ref", "class", "guess", "test", "window_days", "surface", "family",
                "device"}, {"note"})
VERDICT_KEYS = ({"kind", "id", "ts", "verdict", "evidence", "by", "surface", "family", "device"}, set())
DEFAULT_WINDOW = 14
CHECK_TIMEOUT_S = 120


# ------------------------------------------------------------------------------ rows

def _now() -> datetime:
    return datetime.now(timezone.utc)


def _ts(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_ts(s: str) -> Optional[datetime]:
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def read_rows(root: Path) -> list[tuple[int, str]]:
    p = root / LOG_REL
    if not p.is_file():
        return []
    return [(i, line) for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
            if line.strip()]


def load(root: Path) -> list[dict]:
    out = []
    for _, raw in read_rows(root):
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            out.append(obj)
    return out


def _keys_ok(obj: dict, spec: tuple[set, set], what: str) -> list[str]:
    need, opt = spec
    errs = [f"{what}: missing {k}" for k in sorted(need - obj.keys())]
    errs += [f"{what}: unknown key {k}" for k in sorted(obj.keys() - need - opt)]
    return errs


def validate_test(test, root: Path) -> list[str]:
    if not isinstance(test, dict) or test.get("type") not in TEST_KEYS:
        return [f"test: type must be one of {sorted(TEST_KEYS)}"]
    t = test["type"]
    errs = _keys_ok(test, TEST_KEYS[t], f"test ({t})")
    if errs:
        return errs
    if t == "route":
        if not isinstance(test["utterance"], str) or not test["utterance"].strip():
            errs.append("test (route): utterance must be a non-empty string")
        for k in ("expect", "forbid"):
            v = test.get(k, [])
            if not isinstance(v, list) or not all(isinstance(s, str) and s for s in v):
                errs.append(f"test (route): {k} must be a list of skill names")
        if not test["expect"] and not test.get("forbid"):
            errs.append("test (route): expect or forbid must name at least one skill")
    elif t == "check":
        tool = test["tool"]
        if not (isinstance(tool, str) and re.fullmatch(r"09-tools/[A-Za-z0-9_.-]+\.py", tool)):
            errs.append("test (check): tool must be a 09-tools/<name>.py path")
        elif not (root / tool).is_file():
            errs.append(f"test (check): {tool} does not exist")
        args = test.get("args", [])
        if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
            errs.append("test (check): args must be a list of strings")
    elif t == "repeat":
        if not (isinstance(test["pattern"], str) and SLUG.match(test["pattern"])):
            errs.append("test (repeat): pattern must be a rule-of-three slug")
    return errs


def validate_rows(rows: list[dict], root: Path) -> list[str]:
    errs: list[str] = []
    ids: dict[str, dict] = {}
    for n, r in enumerate(rows, 1):
        where = f"row {n}"
        kind = r.get("kind")
        if kind == "change":
            e = _keys_ok(r, CHANGE_KEYS, where)
            if not e:
                if not SLUG.match(str(r["id"])):
                    e.append(f"{where}: id must be a slug")
                elif r["id"] in ids:
                    e.append(f"{where}: id {r['id']} is already used")
                if _parse_ts(r["ts"]) is None:
                    e.append(f"{where}: ts must be ISO-8601 UTC")
                ref = str(r["ref"])
                if not (SHA.match(ref) or (root / ref).exists()):
                    e.append(f"{where}: ref {ref!r} is neither a SHA nor an existing path")
                if r["class"] not in CLASSES:
                    e.append(f"{where}: class must be one of {sorted(CLASSES)}")
                if not isinstance(r["guess"], str) or len(r["guess"].strip()) < 10:
                    e.append(f"{where}: guess must be the decision-rule sentence")
                if not isinstance(r["window_days"], int) or not 1 <= r["window_days"] <= 365:
                    e.append(f"{where}: window_days must be 1-365")
                if len(str(r.get("note", ""))) > 200:
                    e.append(f"{where}: note is over 200 characters")
                e += [f"{where}: {m}" for m in validate_test(r["test"], root)]
                ids[r["id"]] = r
            errs += e
        elif kind == "verdict":
            e = _keys_ok(r, VERDICT_KEYS, where)
            if not e:
                if r["id"] not in ids:
                    e.append(f"{where}: verdict names unknown change {r['id']!r}")
                if r["verdict"] not in VERDICTS:
                    e.append(f"{where}: verdict must be one of {sorted(VERDICTS)}")
                if r["by"] not in ("check", "sean"):
                    e.append(f"{where}: by must be check or sean")
                if _parse_ts(r["ts"]) is None:
                    e.append(f"{where}: ts must be ISO-8601 UTC")
            errs += e
        else:
            errs.append(f"{where}: kind must be change or verdict")
    return errs


# ------------------------------------------------------------------------------ state

def state(rows: list[dict]) -> dict[str, dict]:
    """Per change: the row, its verdicts in order, whether it's closed, and when it's next due."""
    out: dict[str, dict] = {}
    for r in rows:
        if r.get("kind") == "change":
            out[r["id"]] = {"change": r, "verdicts": []}
        elif r.get("kind") == "verdict" and r.get("id") in out:
            out[r["id"]]["verdicts"].append(r)
    for s in out.values():
        c = s["change"]
        vs = s["verdicts"]
        s["closed"] = next((v["verdict"] for v in reversed(vs) if v["verdict"] in CLOSING), None)
        probations = [v for v in vs if v["verdict"] == "probation"]
        s["probations"] = len(probations)
        start = _parse_ts(probations[-1]["ts"] if probations else c["ts"]) or _now()
        s["due_at"] = start + timedelta(days=int(c.get("window_days", DEFAULT_WINDOW)))
    return out


def due(rows: list[dict], now: Optional[datetime] = None) -> list[dict]:
    now = now or _now()
    return [s for s in state(rows).values() if not s["closed"] and s["due_at"] <= now]


# ------------------------------------------------------------------------------ tests

def _loadset(root: Path, utterance: str) -> list[str]:
    res = subprocess.run([sys.executable, str(TOOLS / "skill-loadset.py"), "--json", utterance],
                         cwd=root, capture_output=True, text=True, timeout=CHECK_TIMEOUT_S)
    if res.returncode != 0:
        raise RuntimeError(f"skill-loadset.py exited {res.returncode}")
    return list(json.loads(res.stdout).get("load") or [])


def _in_order(expect: list[str], load: list[str]) -> bool:
    it = iter(load)
    return all(any(x == y for y in it) for x in expect)


def run_route(test: dict, root: Path, loadset: Callable[[Path, str], list[str]] = _loadset):
    load = loadset(root, test["utterance"])
    missing = [s for s in test["expect"] if s not in load]
    extra = [s for s in test.get("forbid", []) if s in load]
    if missing or extra:
        bits = ([f"missing {', '.join(missing)}"] if missing else []) + \
               ([f"loaded forbidden {', '.join(extra)}"] if extra else [])
        return "regressed", "; ".join(bits)
    if not _in_order(test["expect"], load):
        return "regressed", f"out of order: loaded {', '.join(load)}"
    return "holds", f"loads {', '.join(load) or 'nothing'}"


def run_check(test: dict, root: Path):
    res = subprocess.run([sys.executable, str(root / test["tool"]), *test.get("args", [])],
                         cwd=root, capture_output=True, text=True, timeout=CHECK_TIMEOUT_S)
    if res.returncode == 0:
        return "holds", f"{test['tool']} exited 0"
    tail = (res.stdout + res.stderr).strip().splitlines()[-1:] or [""]
    return "regressed", f"{test['tool']} exited {res.returncode}: {tail[0][:120]}"


def run_repeat(test: dict, change: dict, root: Path):
    since = _parse_ts(change["ts"])
    hits = []
    p = root / "06-context/rule-of-three.jsonl"
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            t = _parse_ts(r.get("ts", ""))
            if r.get("pattern") == test["pattern"] and t and since and t > since:
                hits.append(r.get("instance_ref", "?"))
    if hits:
        return "regressed", f"pattern {test['pattern']} came back {len(hits)} time(s): {', '.join(hits[:3])}"
    return "holds", f"pattern {test['pattern']} has not come back"


def evaluate(s: dict, root: Path, loadset: Callable[[Path, str], list[str]] = _loadset) -> tuple[str, str]:
    c = s["change"]
    t = c["test"]
    try:
        if t["type"] == "route":
            return run_route(t, root, loadset)
        if t["type"] == "check":
            return run_check(t, root)
        if t["type"] == "repeat":
            return run_repeat(t, c, root)
        return "probation", "no test can prove this guess; Sean closes it"
    except Exception as exc:  # noqa: BLE001 - a test that can't run is probation, not a crash
        return "probation", f"test could not run ({exc.__class__.__name__}: {str(exc)[:100]})"


# ------------------------------------------------------------------------------ CLI

def _detect(root: Path) -> dict:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    try:
        import profile_resolve as pr  # the one home for detect_surface / current_device
        det = pr.detect_surface(root=root)
        try:
            dev = str(pr.current_device(root=root).get("id") or "unknown")
        except Exception:  # noqa: BLE001
            dev = "unknown"
        return {"surface": det.get("acting_host") or "unknown", "family": det.get("family") or "unknown",
                "device": dev}
    except Exception:  # noqa: BLE001
        return {"surface": "unknown", "family": "unknown", "device": "unknown"}


def _append(root: Path, row: dict) -> None:
    p = root / LOG_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def cmd_add(args, root: Path) -> int:
    try:
        test = json.loads(args.test)
    except json.JSONDecodeError as exc:
        print(f"--test is not JSON: {exc}", file=sys.stderr)
        return 2
    row = {"kind": "change", "id": args.id, "ts": _ts(_now()), "ref": args.ref, "class": args.cls,
           "guess": args.guess, "test": test, "window_days": args.window_days, **_detect(root)}
    if args.note:
        row["note"] = args.note
    errs = validate_rows(load(root) + [row], root)
    errs = [e for e in errs if e.startswith(f"row {len(load(root)) + 1}:")]
    if errs:
        print("\n".join(errs), file=sys.stderr)
        return 1
    if args.print:
        print(json.dumps(row, ensure_ascii=False))
        return 0
    _append(root, row)
    print(f"recorded {args.id}; verdict due in {args.window_days} days")
    return 0


def cmd_verdict(args, root: Path) -> int:
    st = state(load(root))
    if args.id not in st:
        print(f"no change {args.id!r}", file=sys.stderr)
        return 1
    row = {"kind": "verdict", "id": args.id, "ts": _ts(_now()), "verdict": args.verdict,
           "evidence": args.evidence[:200], "by": "sean", **_detect(root)}
    _append(root, row)
    print(f"{args.id}: {args.verdict}")
    return 0


def cmd_check(args, root: Path) -> int:
    rows = load(root)
    st = state(rows)
    if args.id:
        if args.id not in st:
            print(f"no change {args.id!r}", file=sys.stderr)
            return 1
        targets = [st[args.id]]
    elif args.due:
        targets = due(rows)
    else:
        targets = [s for s in st.values() if not s["closed"]]
    results = []
    stamp = _detect(root) if args.write else {}
    for s in targets:
        v, ev = evaluate(s, root)
        needs_sean = v == "regressed" or (v == "probation" and s["probations"] >= 1)
        results.append({"id": s["change"]["id"], "verdict": v, "evidence": ev, "needs_sean": needs_sean})
        if args.write:
            _append(root, {"kind": "verdict", "id": s["change"]["id"], "ts": _ts(_now()), "verdict": v,
                           "evidence": ev[:200], "by": "check", **stamp})
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            flag = "  → ask Sean" if r["needs_sean"] else ""
            print(f"{r['verdict']:<10} {r['id']}: {r['evidence']}{flag}")
        if not results:
            print("nothing to check")
    return 1 if any(r["verdict"] == "regressed" for r in results) else 0


def cmd_list(args, root: Path) -> int:
    for s in state(load(root)).values():
        if args.open and s["closed"]:
            continue
        c = s["change"]
        last = s["verdicts"][-1]["verdict"] if s["verdicts"] else "open"
        print(f"{c['id']:<32} {c['class']:<10} {last:<10} due {s['due_at']:%Y-%m-%d}  {c['test']['type']}")
    return 0


def cmd_due(args, root: Path) -> int:
    d = due(load(root))
    if args.json:
        print(json.dumps([{"id": s["change"]["id"], "due_at": _ts(s["due_at"])} for s in d]))
    else:
        for s in d:
            print(f"{s['change']['id']} (due {s['due_at']:%Y-%m-%d})")
    return 0


def check(root: Path = ROOT) -> dict:
    """For workspace-harness: row validity, plus open counts for the note."""
    rows = load(root)
    raw = read_rows(root)
    errs = [f"line {i}: not JSON" for i, line in raw if not _is_json(line)]
    errs += validate_rows(rows, root)
    st = state(rows)
    return {"rows": len(rows), "failures": errs,
            "open": sum(1 for s in st.values() if not s["closed"]), "due": len(due(rows))}


def _is_json(line: str) -> bool:
    try:
        return isinstance(json.loads(line), dict)
    except json.JSONDecodeError:
        return False


def summary(root: Path = ROOT) -> Optional[str]:
    """One session-card notice, or None. Reads the log only; runs no tests."""
    rows = load(root)
    if not rows:
        return None
    st = state(rows)
    d = len(due(rows))
    reg = sum(1 for s in st.values() if s["closed"] == "regressed")
    bits = ([f"{d} change(s) due for a verdict"] if d else []) + ([f"{reg} regressed"] if reg else [])
    if not bits:
        return None
    return "Change ledger: " + " · ".join(bits) + " — python3 09-tools/change-ledger.py check --due"


def cmd_validate(args, root: Path) -> int:
    res = check(root)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for f in res["failures"]:
            print(f"FAIL {f}")
        print(f"{res['rows']} row(s), {res['open']} open, {res['due']} due")
    return 1 if res["failures"] else 0


def self_test() -> int:
    fails = []

    def expect(name: str, ok: bool) -> None:
        if not ok:
            fails.append(name)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "06-context").mkdir()
        (root / "09-tools").mkdir()
        (root / "09-tools/ok.py").write_text("import sys; sys.exit(0)\n")
        (root / "09-tools/bad.py").write_text("import sys; print('nope'); sys.exit(3)\n")
        t0 = _now() - timedelta(days=20)
        base = {"kind": "change", "ts": _ts(t0), "ref": "abc1234", "class": "route",
                "guess": "If I add the trigger, the next agent loads found-color first.",
                "window_days": 14, "surface": "x", "family": "x", "device": "unknown"}
        route = {**base, "id": "r1", "test": {"type": "route", "utterance": "u", "expect": ["a", "c"],
                                              "forbid": ["z"]}}
        chk_ok = {**base, "id": "c1", "test": {"type": "check", "tool": "09-tools/ok.py"}}
        chk_bad = {**base, "id": "c2", "test": {"type": "check", "tool": "09-tools/bad.py"}}
        rep = {**base, "id": "p1", "test": {"type": "repeat", "pattern": "some-gap"}}
        none = {**base, "id": "n1", "test": {"type": "none"}}
        rows = [route, chk_ok, chk_bad, rep, none]
        expect("valid rows pass", not validate_rows(rows, root))
        expect("duplicate id fails", bool(validate_rows(rows + [dict(route)], root)))
        expect("unknown key fails", bool(validate_rows([{**route, "extra": 1}], root)))
        expect("bad test type fails", bool(validate_rows([{**route, "test": {"type": "vibes"}}], root)))
        expect("missing tool fails", bool(validate_rows(
            [{**chk_ok, "test": {"type": "check", "tool": "09-tools/gone.py"}}], root)))
        expect("tool outside 09-tools fails", bool(validate_rows(
            [{**chk_ok, "test": {"type": "check", "tool": "../evil.py"}}], root)))
        expect("verdict for unknown change fails", bool(validate_rows(
            [{"kind": "verdict", "id": "ghost", "ts": _ts(t0), "verdict": "holds", "evidence": "",
              "by": "check", "surface": "x", "family": "x", "device": "x"}], root)))
        expect("all five are due", len(due(rows)) == 5)
        expect("not due inside the window", not due(rows, now=t0 + timedelta(days=3)))

        st = state(rows)
        good = lambda r, u: ["a", "b", "c"]  # noqa: E731
        expect("route holds in order", evaluate(st["r1"], root, good)[0] == "holds")
        expect("route regresses when missing", evaluate(st["r1"], root, lambda r, u: ["a"])[0] == "regressed")
        expect("route regresses on forbid", evaluate(st["r1"], root, lambda r, u: ["a", "c", "z"])[0] == "regressed")
        expect("route regresses out of order", evaluate(st["r1"], root, lambda r, u: ["c", "a"])[0] == "regressed")
        expect("check holds on exit 0", evaluate(st["c1"], root)[0] == "holds")
        expect("check regresses on exit 3", evaluate(st["c2"], root)[0] == "regressed")
        expect("repeat holds with no new rows", evaluate(st["p1"], root)[0] == "holds")
        (root / "06-context/rule-of-three.jsonl").write_text(json.dumps(
            {"ts": _ts(t0 + timedelta(days=2)), "pattern": "some-gap", "instance_ref": "x.md"}) + "\n")
        expect("repeat regresses when the gap returns", evaluate(st["p1"], root)[0] == "regressed")
        expect("none is probation", evaluate(st["n1"], root)[0] == "probation")
        expect("a crashing test is probation", evaluate(st["r1"], root, lambda r, u: 1 / 0)[0] == "probation")

        closed = rows + [{"kind": "verdict", "id": "r1", "ts": _ts(t0 + timedelta(days=15)),
                          "verdict": "holds", "evidence": "", "by": "check", "surface": "x",
                          "family": "x", "device": "x"}]
        expect("a closed change is not due", "r1" not in {s["change"]["id"] for s in due(closed)})
        prob = rows + [{"kind": "verdict", "id": "n1", "ts": _ts(_now() - timedelta(days=1)),
                        "verdict": "probation", "evidence": "", "by": "check", "surface": "x",
                        "family": "x", "device": "x"}]
        expect("probation extends the window", "n1" not in {s["change"]["id"] for s in due(prob)})
        expect("summary is None with no log", summary(root) is None)

    if fails:
        print("change-ledger self-test FAILED:\n  " + "\n  ".join(fails))
        return 1
    print("change-ledger self-test: ok")
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="The change evaluator's ledger (Synapse plan 16).")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    a = sub.add_parser("add")
    a.add_argument("--id", required=True)
    a.add_argument("--ref", required=True)
    a.add_argument("--class", dest="cls", required=True, choices=sorted(CLASSES))
    a.add_argument("--guess", required=True)
    a.add_argument("--test", required=True, help="JSON object; see the module docstring")
    a.add_argument("--window-days", type=int, default=DEFAULT_WINDOW)
    a.add_argument("--note")
    a.add_argument("--print", action="store_true", help="print the row instead of appending (no shell surfaces)")
    lst = sub.add_parser("list")
    lst.add_argument("--open", action="store_true")
    d = sub.add_parser("due")
    d.add_argument("--json", action="store_true")
    c = sub.add_parser("check")
    g = c.add_mutually_exclusive_group()
    g.add_argument("--due", action="store_true")
    g.add_argument("--id")
    c.add_argument("--write", action="store_true", help="append the verdicts to the log")
    c.add_argument("--json", action="store_true")
    v = sub.add_parser("verdict")
    v.add_argument("--id", required=True)
    v.add_argument("--verdict", required=True, choices=sorted(VERDICTS))
    v.add_argument("--evidence", required=True)
    val = sub.add_parser("validate")
    val.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    cmds = {"add": cmd_add, "list": cmd_list, "due": cmd_due, "check": cmd_check,
            "verdict": cmd_verdict, "validate": cmd_validate}
    if args.cmd not in cmds:
        ap.print_help()
        return 2
    return cmds[args.cmd](args, ROOT)


if __name__ == "__main__":
    sys.exit(main())
