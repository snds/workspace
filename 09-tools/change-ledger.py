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
                {"type": "route",  "utterance": str, "expect": [skill, …], "forbid": [skill, …],
                 "exact": bool}
                {"type": "check",  "tool": "09-tools/<name>.py", "args": [str, …],
                 "inconclusive": [int, …]}   (optional: exit codes that mean "could not decide")
                {"type": "repeat", "pattern": <rule-of-three slug>}
                {"type": "none"}   (only Sean can close it; `check` never reaches holds)
                {"type": "cost",   "metric": <token metric>, "max_increase": int}
    window_days   days until the verdict is due (default 14)
    surface, family, device   stamped like rule_of_three.py rows
    fires     optional: vault paths whose routing shows the change in use (e.g. its SKILL.md);
              turns on the dead test and the session window
    window_sessions   optional, with fires: relevant sessions the verdict waits for (default 5)
    baseline  set by `add` for a cost test: the metric's value when the change was recorded
    note      optional, one line (<= 200 chars)

  verdict row
    kind      "verdict"
    id        the change's id
    ts        ISO-8601 UTC
    verdict   holds | probation | regressed | dead
    evidence  one line: what the test saw
    by        "check" (this tool) or "sean" (a manual verdict)
    surface, family, device

Tests (the cheap, no-agent ones from plan 16 §3):
  route   holds when every `expect` skill loads, in the given order, and no `forbid` skill loads;
          with `exact`, nothing outside the expected skills' own load chains loads either (a
          trigger thief adds a skill rather than removing one)
  check   holds when the named 09-tools script exits 0 (timeout 120 s)
  repeat  holds when the rule-of-three log has no row for the pattern after the change's ts
  cost    holds when the harness token metric is inside its budget and no more than
          `max_increase` (default 200) above the baseline recorded at `add`
  dead    (any change with `fires`) dead when no routed turn reached a `fires` path in the window,
          read from this device's route log (prompt_route.py, telemetry/routes/*.jsonl). With
          no route log, or one that starts after the window does, the dead test is skipped and
          the evidence says so. The log is per device: a dead verdict means "not used here".
  A test that can't run gives probation. A failed test gives regressed. A second probation is
  reported as needing Sean. A check whose script exits with a code listed in `inconclusive` also
  gives probation: the script ran and could not decide (capability-trial.py exits 2 for "unproven"),
  which is neither a pass nor a regression.

Due (D185: days and relevant sessions, whichever comes later): a change with no closing verdict
(holds, regressed, dead) whose window_days have passed since its own ts, or since its latest
probation. With `fires`, it also waits for window_sessions relevant sessions in the route log;
a change that never fired is due at window_days (the dead test decides), and any change is due
at four times window_days however few sessions it saw.

Usage:
  python3 09-tools/change-ledger.py add --id <slug> --ref <sha-or-path> --class <class> \\
      --guess "<sentence>" --test '<json>' [--window-days N] [--note <text>] [--print]
  python3 09-tools/change-ledger.py list [--open]
  python3 09-tools/change-ledger.py due [--json]
  python3 09-tools/change-ledger.py check [--due | --id <slug>] [--write] [--json]
  python3 09-tools/change-ledger.py verdict --id <slug> --verdict <v> --evidence "<line>"   (Sean's)
  python3 09-tools/change-ledger.py validate [--json]
  python3 09-tools/change-ledger.py find <word> [<word> …] [--failed] [--json]   (before a mint)
  python3 09-tools/change-ledger.py mints [--days N] [--json]   (recent mints with no row)
  python3 09-tools/change-ledger.py --self-test

find   every change whose id, ref, class, guess, note, test or fires holds all the words, with its
       latest verdict. Run it before a mint: a regressed or dead row for the same fix means the
       fix was tried and didn't work. A rename or a narrower scope is not a new fix.
mints  mint-shaped files (a skill's SKILL.md, a 09-tools script, a knowledge entry) git saw added
       in the last 30 days, and since the ledger itself was, that no change row names by path, by adding commit or in `fires`. A
       list, never a failure: not every new file is a self-improve mint. The session card and the
       harness note show the count, so an empty ledger can't pass for a quiet one.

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
    "route": ({"type", "utterance", "expect"}, {"forbid", "exact"}),
    "check": ({"type", "tool"}, {"args", "inconclusive"}),
    "repeat": ({"type", "pattern"}, set()),
    "cost": ({"type", "metric"}, {"max_increase"}),
    "none": ({"type"}, set()),
}
COST_METRICS = ("session_floor", "contract_floor", "claude_floor", "cursor_floor", "web_pack",
                "loadset_p95", "loadset_max", "worst_case_legal")
DEFAULT_MAX_INCREASE = 200
DEFAULT_WINDOW_SESSIONS = 5
WINDOW_CAP = 4
ROUTE_LOG_REL = (".config", "snds-workspace", "telemetry", "routes")
CHANGE_KEYS = ({"kind", "id", "ts", "ref", "class", "guess", "test", "window_days", "surface", "family",
                "device"}, {"note", "fires", "window_sessions", "baseline"})
VERDICT_KEYS = ({"kind", "id", "ts", "verdict", "evidence", "by", "surface", "family", "device"}, set())
DEFAULT_WINDOW = 14
MINT_WINDOW_DAYS = 30
MINT_PATH = re.compile(r"^(03-skills/[^/]+/SKILL\.md|09-tools/[A-Za-z0-9_-]+\.py|08-knowledge/(?:[^/_][^/]*/)*[^/_][^/]*\.md)$")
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
        if "exact" in test and not isinstance(test["exact"], bool):
            errs.append("test (route): exact must be true or false")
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
        inc = test.get("inconclusive", [])
        if not isinstance(inc, list) or not all(isinstance(c, int) and not isinstance(c, bool) and c != 0 for c in inc):
            errs.append("test (check): inconclusive must be a list of non-zero exit codes")
    elif t == "repeat":
        if not (isinstance(test["pattern"], str) and SLUG.match(test["pattern"])):
            errs.append("test (repeat): pattern must be a rule-of-three slug")
    elif t == "cost":
        if test["metric"] not in COST_METRICS:
            errs.append(f"test (cost): metric must be one of {list(COST_METRICS)}")
        mi = test.get("max_increase", DEFAULT_MAX_INCREASE)
        if not isinstance(mi, int) or mi < 0:
            errs.append("test (cost): max_increase must be a whole number of tokens, 0 or more")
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
                fires = r.get("fires")
                if fires is not None:
                    if not (isinstance(fires, list) and fires and all(isinstance(f, str) for f in fires)):
                        e.append(f"{where}: fires must be a non-empty list of vault paths")
                    else:
                        e += [f"{where}: fires path {f} does not exist" for f in fires
                              if not (root / f).exists()]
                ws = r.get("window_sessions")
                if ws is not None and (fires is None or not isinstance(ws, int) or not 1 <= ws <= 100):
                    e.append(f"{where}: window_sessions must be 1-100, and only with fires")
                if isinstance(r["test"], dict) and r["test"].get("type") == "cost":
                    if not isinstance(r.get("baseline"), int):
                        e.append(f"{where}: a cost test needs the baseline that add records")
                elif "baseline" in r:
                    e.append(f"{where}: baseline belongs only to a cost test")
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


# ------------------------------------------------------------------------------ route log

def read_route_log(home: Optional[Path] = None) -> list[dict]:
    """This device's routed turns (prompt_route.py). [] when there is no log."""
    d = (home or Path.home()).joinpath(*ROUTE_LOG_REL)
    out = []
    if not d.is_dir():
        return out
    for f in sorted(d.glob("*.jsonl")):
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(r, dict) and _parse_ts(r.get("ts", "")):
                out.append(r)
    return out


def fire_stats(change: dict, routes: list[dict]) -> Optional[dict]:
    """Relevant sessions for a change with `fires`, or None when the change has no `fires`.
    covered is False when there's no log, or the log starts after the change was recorded."""
    fires = change.get("fires")
    if not fires:
        return None
    since = _parse_ts(change["ts"])
    if not routes:
        return {"covered": False, "sessions": 0, "log_from": None}
    first = min(_parse_ts(r["ts"]) for r in routes)
    hits = set()
    for r in routes:
        t = _parse_ts(r["ts"])
        if t and since and t >= since and set(fires) & set(r.get("targets") or []):
            hits.add(r.get("session") or r["ts"])
    return {"covered": bool(since and first <= since), "sessions": len(hits), "log_from": _ts(first)}


# ------------------------------------------------------------------------------ state

def state(rows: list[dict], routes: Optional[list[dict]] = None) -> dict[str, dict]:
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
        days = int(c.get("window_days", DEFAULT_WINDOW))
        s["due_at"] = start + timedelta(days=days)
        s["cap_at"] = start + timedelta(days=days * WINDOW_CAP)
        s["fires"] = fire_stats(c, routes or [])
    return out


def is_due(s: dict, now: datetime) -> bool:
    if s["closed"] or s["due_at"] > now:
        return False
    f = s["fires"]
    if not f or not f["covered"] or f["sessions"] == 0 or s["cap_at"] <= now:
        return True
    return f["sessions"] >= int(s["change"].get("window_sessions", DEFAULT_WINDOW_SESSIONS))


def due(rows: list[dict], now: Optional[datetime] = None, routes: Optional[list[dict]] = None) -> list[dict]:
    now = now or _now()
    return [s for s in state(rows, routes).values() if is_due(s, now)]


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


def load_chains(root: Path) -> dict:
    """The registry's precomputed load chains (generated, never hand-edited)."""
    try:
        reg = json.loads((root / "03-skills/skills.registry.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return reg.get("load_chains") or {}


def run_route(test: dict, root: Path, loadset: Callable[[Path, str], list[str]] = _loadset,
              chains: Optional[dict] = None):
    load = loadset(root, test["utterance"])
    missing = [s for s in test["expect"] if s not in load]
    extra = [s for s in test.get("forbid", []) if s in load]
    if missing or extra:
        bits = ([f"missing {', '.join(missing)}"] if missing else []) + \
               ([f"loaded forbidden {', '.join(extra)}"] if extra else [])
        return "regressed", "; ".join(bits)
    if test.get("exact"):
        chains = load_chains(root) if chains is None else chains
        allowed = {s for e in test["expect"] for s in (chains.get(e) or [e])}
        stray = [s for s in load if s not in allowed]
        if stray:
            return "regressed", f"also loaded {', '.join(stray)}, which it didn't ask for"
    if not _in_order(test["expect"], load):
        return "regressed", f"out of order: loaded {', '.join(load)}"
    return "holds", f"loads {', '.join(load) or 'nothing'}"


def run_check(test: dict, root: Path):
    res = subprocess.run([sys.executable, str(root / test["tool"]), *test.get("args", [])],
                         cwd=root, capture_output=True, text=True, timeout=CHECK_TIMEOUT_S)
    if res.returncode == 0:
        return "holds", f"{test['tool']} exited 0"
    tail = (res.stdout + res.stderr).strip().splitlines()[-1:] or [""]
    verdict = "probation" if res.returncode in test.get("inconclusive", []) else "regressed"
    return verdict, f"{test['tool']} exited {res.returncode}: {tail[0][:120]}"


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


def token_metrics(root: Path) -> tuple[dict, dict]:
    """(measured, budgets) from the harness token lane, the one home for those numbers."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("workspace_harness", root / "09-tools" / "workspace-harness.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lane = mod.run_tokens()
    return dict(lane.get("measured") or {}), dict(lane.get("budgets") or {})


def run_cost(test: dict, change: dict, root: Path, metrics: Callable[[Path], tuple[dict, dict]] = token_metrics):
    measured, budgets = metrics(root)
    m = test["metric"]
    now, base = measured[m], int(change["baseline"])
    budget = budgets.get(m)
    allowed = int(test.get("max_increase", DEFAULT_MAX_INCREASE))
    if budget is not None and now > budget:
        return "regressed", f"{m} {now:,} is over its budget {budget:,} (was {base:,})"
    if now - base > allowed:
        return "regressed", f"{m} grew {now - base:,} tokens ({base:,} → {now:,}), more than {allowed:,}"
    return "holds", f"{m} {base:,} → {now:,}" + (f", budget {budget:,}" if budget is not None else "")


def evaluate(s: dict, root: Path, loadset: Callable[[Path, str], list[str]] = _loadset,
             metrics: Callable[[Path], tuple[dict, dict]] = token_metrics,
             now: Optional[datetime] = None) -> tuple[str, str]:
    c = s["change"]
    t = c["test"]
    try:
        if t["type"] == "route":
            v, ev = run_route(t, root, loadset)
        elif t["type"] == "check":
            v, ev = run_check(t, root)
        elif t["type"] == "repeat":
            v, ev = run_repeat(t, c, root)
        elif t["type"] == "cost":
            v, ev = run_cost(t, c, root, metrics)
        else:
            v, ev = "probation", "no test can prove this guess; Sean closes it"
    except Exception as exc:  # noqa: BLE001 - a test that can't run is probation, not a crash
        v, ev = "probation", f"test could not run ({exc.__class__.__name__}: {str(exc)[:100]})"
    return apply_fires(s, v, ev, now or _now())


def apply_fires(s: dict, v: str, ev: str, now: datetime) -> tuple[str, str]:
    """The dead test and the session window, on top of the change's own test."""
    f = s.get("fires")
    if not f:
        return v, ev
    if not f["covered"]:
        why = "no route log on this device" if not f["log_from"] else f"route log starts {f['log_from'][:10]}"
        return v, f"{ev}; dead test skipped ({why})"
    if f["sessions"] == 0:
        return "dead", f"no routed turn on this device reached {', '.join(s['change']['fires'])} since {s['change']['ts'][:10]}"
    need = int(s["change"].get("window_sessions", DEFAULT_WINDOW_SESSIONS))
    if f["sessions"] < need and v == "holds":
        return "probation", f"{ev}; only {f['sessions']} of {need} relevant sessions by the window's cap"
    return v, f"{ev}; {f['sessions']} relevant session(s) on this device"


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
    if args.fires:
        row["fires"] = args.fires
    if args.window_sessions is not None:
        row["window_sessions"] = args.window_sessions
    if isinstance(test, dict) and test.get("type") == "cost" and test.get("metric") in COST_METRICS:
        try:
            row["baseline"] = int(token_metrics(root)[0][test["metric"]])
        except Exception as exc:  # noqa: BLE001
            print(f"could not read {test['metric']} for the baseline: {exc}", file=sys.stderr)
            return 1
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
    routes = read_route_log()
    st = state(rows, routes)
    if args.id:
        if args.id not in st:
            print(f"no change {args.id!r}", file=sys.stderr)
            return 1
        targets = [st[args.id]]
    elif args.due:
        targets = due(rows, routes=routes)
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
    d = due(load(root), routes=read_route_log())
    if args.json:
        print(json.dumps([{"id": s["change"]["id"], "due_at": _ts(s["due_at"])} for s in d]))
    else:
        for s in d:
            print(f"{s['change']['id']} (due {s['due_at']:%Y-%m-%d})")
    return 0


def find(rows: list[dict], words: list[str]) -> list[dict]:
    """Changes whose own text holds every word (case-blind), in log order."""
    want = [w.lower() for w in words if w.strip()]
    hits = []
    for s in state(rows).values():
        c = s["change"]
        hay = " ".join([c["id"], str(c.get("ref", "")), str(c.get("class", "")), str(c.get("guess", "")),
                        str(c.get("note", "")), json.dumps(c.get("test", {}), ensure_ascii=False),
                        " ".join(c.get("fires", []))]).lower()
        if want and all(w in hay for w in want):
            hits.append(s)
    return hits


def cmd_find(args, root: Path) -> int:
    hits = find(load(root), args.words)
    if args.failed:
        hits = [s for s in hits if s["closed"] in ("regressed", "dead")]
    out = []
    for s in hits:
        c = s["change"]
        last = s["verdicts"][-1] if s["verdicts"] else None
        out.append({"id": c["id"], "class": c["class"], "ref": c["ref"], "guess": c["guess"],
                    "verdict": last["verdict"] if last else "open",
                    "evidence": last["evidence"] if last else "",
                    "failed_before": s["closed"] in ("regressed", "dead")})
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    for o in out:
        flag = "  ← tried before and it didn't work" if o["failed_before"] else ""
        print(f"{o['verdict']:<10} {o['id']} ({o['class']}, {o['ref']}){flag}\n           guess: {o['guess']}"
              + (f"\n           saw:   {o['evidence']}" if o["evidence"] else ""))
    if not out:
        print("no matching change")
    return 0


def recent_adds(root: Path, days: int = MINT_WINDOW_DAYS) -> list[dict]:
    """Mint-shaped files git saw added in the last `days`, after the ledger's own first commit,
    and that still exist. [] without git or before the ledger is tracked."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], capture_output=True, text=True, cwd=str(root),
                              timeout=20, check=True).stdout
    try:
        # Nothing added before the ledger existed could have had a row, so the log starts there.
        born = git("log", "--diff-filter=A", "--format=%H", "--", LOG_REL).split()
        if not born:
            return []
        log = git("log", f"{born[-1]}..HEAD", f"--since={int(days)} days ago", "--diff-filter=A",
                  "--name-only", "--format=#%H %cs", "--", "03-skills", "09-tools", "08-knowledge")
    except (OSError, subprocess.SubprocessError):
        return []
    out, sha, day, seen = [], "", "", set()
    for line in log.splitlines():
        if line.startswith("#"):
            sha, _, day = line[1:].partition(" ")
        elif line and MINT_PATH.match(line) and line not in seen and (root / line).is_file():
            seen.add(line)
            out.append({"path": line, "sha": sha, "date": day})
    return out


def unledgered(rows: list[dict], adds: list[dict]) -> list[dict]:
    """The adds no change row names: by path, by the adding commit, or in `fires`."""
    changes = [r for r in rows if r.get("kind") == "change"]
    refs = {str(c.get("ref", "")) for c in changes}
    fired = {p for c in changes for p in c.get("fires", [])}
    shas = [r for r in refs if SHA.match(r)]
    return [a for a in adds if a["path"] not in refs and a["path"] not in fired
            and not any(a["sha"].startswith(r) for r in shas)]


def cmd_mints(args, root: Path) -> int:
    miss = unledgered(load(root), recent_adds(root, args.days))
    if args.json:
        print(json.dumps(miss, indent=2))
        return 0
    for m in miss:
        print(f"{m['date']} {m['sha'][:8]} {m['path']}")
    print(f"{len(miss)} file(s) added in the last {args.days} days with no change row"
          + (" — if self-improve minted one, record its guess: change-ledger.py add …" if miss else ""))
    return 0


def check(root: Path = ROOT) -> dict:
    """For workspace-harness: row validity, plus open counts for the note."""
    rows = load(root)
    raw = read_rows(root)
    errs = [f"line {i}: not JSON" for i, line in raw if not _is_json(line)]
    errs += validate_rows(rows, root)
    st = state(rows)
    return {"rows": len(rows), "failures": errs,
            "open": sum(1 for s in st.values() if not s["closed"]), "due": len(due(rows)),
            "unledgered": len(unledgered(rows, recent_adds(root)))}


def _is_json(line: str) -> bool:
    try:
        return isinstance(json.loads(line), dict)
    except json.JSONDecodeError:
        return False


def summary(root: Path = ROOT) -> Optional[str]:
    """One session-card notice, or None. Reads the log and one `git log`; runs no tests."""
    rows = load(root)
    miss = len(unledgered(rows, recent_adds(root)))
    routes = read_route_log()
    st = state(rows, routes)
    d = len(due(rows, routes=routes))
    reg = sum(1 for s in st.values() if s["closed"] == "regressed")
    # An open change with two or more probations has been asked about and is still undecided.
    waiting = sum(1 for s in st.values() if not s["closed"] and s["probations"] >= 2)
    bits = ([f"{d} change(s) due for a verdict"] if d else []) + ([f"{reg} regressed"] if reg else []) \
        + ([f"{waiting} waiting on Sean"] if waiting else [])
    cmds = ["python3 09-tools/change-ledger.py check --due --write"] if bits else []
    if miss:
        bits.append(f"{miss} recent mint(s) with no row")
        cmds.append("python3 09-tools/change-ledger.py mints")
    if not bits:
        return None
    return "Change ledger: " + " · ".join(bits) + " — " + " · ".join(cmds)


def cmd_validate(args, root: Path) -> int:
    res = check(root)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for f in res["failures"]:
            print(f"FAIL {f}")
        print(f"{res['rows']} row(s), {res['open']} open, {res['due']} due, "
              f"{res['unledgered']} recent mint(s) with no row")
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
        ex = {"type": "route", "utterance": "u", "expect": ["c"], "exact": True}
        thief = lambda r, u: ["a", "c", "t"]  # noqa: E731
        expect("exact allows the expected skill's chain",
               run_route(ex, root, lambda r, u: ["a", "c"], chains={"c": ["a", "c"]})[0] == "holds")
        expect("exact catches a skill it didn't ask for (a trigger thief)",
               run_route(ex, root, thief, chains={"c": ["a", "c"]})[0] == "regressed")
        expect("without exact, the thief goes unnoticed",
               run_route({**ex, "exact": False}, root, thief, chains={"c": ["a", "c"]})[0] == "holds")
        expect("exact must be a boolean", bool(validate_rows(
            [{**route, "test": {**route["test"], "exact": "yes"}}], root)))
        expect("check holds on exit 0", evaluate(st["c1"], root)[0] == "holds")
        expect("check regresses on exit 3", evaluate(st["c2"], root)[0] == "regressed")
        unsure = {**chk_bad, "id": "c3", "test": {"type": "check", "tool": "09-tools/bad.py", "inconclusive": [3]}}
        expect("an exit code declared inconclusive is probation, not regressed",
               evaluate(state([unsure])["c3"], root)[0] == "probation")
        expect("inconclusive must be exit codes", bool(validate_rows(
            [{**chk_ok, "test": {"type": "check", "tool": "09-tools/ok.py", "inconclusive": ["2"]}}], root)))
        expect("exit 0 can't be declared inconclusive", bool(validate_rows(
            [{**chk_ok, "test": {"type": "check", "tool": "09-tools/ok.py", "inconclusive": [0]}}], root)))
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
        asked = [none] + [{"kind": "verdict", "id": "n1", "ts": _ts(_now() - timedelta(days=d)),
                           "verdict": "probation", "evidence": "", "by": "check", "surface": "x",
                           "family": "x", "device": "x"} for d in (3, 1)]
        log_path = root / LOG_REL
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text("\n".join(json.dumps(r) for r in asked) + "\n", encoding="utf-8")
        expect("the card says who is waiting on Sean after a second probation",
               "1 waiting on Sean" in (summary(root) or ""))
        log_path.unlink()

        # cost test
        cost = {**base, "id": "k1", "baseline": 1000,
                "test": {"type": "cost", "metric": "session_floor", "max_increase": 100}}
        expect("a cost row with a baseline is valid", not validate_rows([cost], root))
        expect("a cost row without a baseline fails", bool(validate_rows(
            [{k: v for k, v in cost.items() if k != "baseline"}], root)))
        expect("an unknown cost metric fails", bool(validate_rows(
            [{**cost, "test": {"type": "cost", "metric": "vibes"}}], root)))
        expect("baseline on a non-cost row fails", bool(validate_rows([{**route, "baseline": 5}], root)))
        kst = state([cost])["k1"]
        m = lambda grow, budget: (lambda r: ({"session_floor": 1000 + grow}, {"session_floor": budget}))  # noqa: E731
        expect("cost holds inside the allowance", evaluate(kst, root, metrics=m(50, 2000))[0] == "holds")
        expect("cost regresses past the allowance", evaluate(kst, root, metrics=m(150, 2000))[0] == "regressed")
        expect("cost regresses over budget", evaluate(kst, root, metrics=m(10, 1005))[0] == "regressed")

        # fires: dead test and session window
        (root / "03-skills/x").mkdir(parents=True)
        (root / "03-skills/x/SKILL.md").write_text("x\n")
        fx = {**base, "id": "f1", "fires": ["03-skills/x/SKILL.md"], "window_sessions": 2,
              "test": {"type": "check", "tool": "09-tools/ok.py"}}
        expect("a fires row is valid", not validate_rows([fx], root))
        expect("a missing fires path fails", bool(validate_rows([{**fx, "fires": ["03-skills/gone/SKILL.md"]}], root)))
        expect("window_sessions without fires fails", bool(validate_rows([{**chk_ok, "window_sessions": 3}], root)))
        log0 = {"ts": _ts(t0 - timedelta(days=1)), "session": "s0", "targets": ["03-skills/y/SKILL.md"]}
        hit = lambda d, sid: {"ts": _ts(t0 + timedelta(days=d)), "session": sid, "targets": ["03-skills/x/SKILL.md"]}  # noqa: E731
        st0 = state([fx], [log0])["f1"]
        expect("never fired, covered log: dead", evaluate(st0, root)[0] == "dead")
        expect("never fired is due at window_days", is_due(st0, _now()))
        st_none = state([fx], [])["f1"]
        v, ev = evaluate(st_none, root)
        expect("no route log: dead test skipped, own test decides", v == "holds" and "skipped" in ev)
        late = state([fx], [hit(3, "s1")])["f1"]
        expect("a log that starts after the change: dead test skipped", "skipped" in evaluate(late, root)[1])
        one = state([fx], [log0, hit(2, "s1")])["f1"]
        expect("one of two sessions: not due before the cap", not is_due(one, t0 + timedelta(days=15)))
        expect("one of two sessions: due at the cap", is_due(one, t0 + timedelta(days=57)))
        expect("short of sessions at the cap: probation", evaluate(one, root)[0] == "probation")
        two = state([fx], [log0, hit(2, "s1"), hit(3, "s2"), hit(4, "s2")])["f1"]
        expect("two sessions counted once each: due", is_due(two, t0 + timedelta(days=15)) and two["fires"]["sessions"] == 2)
        expect("enough sessions: own test decides", evaluate(two, root)[0] == "holds")

        # find: the lookup self-improve runs before a mint
        fst = rows + [{"kind": "verdict", "id": "c2", "ts": _ts(t0 + timedelta(days=15)),
                       "verdict": "regressed", "evidence": "exit 3", "by": "check", "surface": "x",
                       "family": "x", "device": "x"}]
        expect("find matches on the guess, case-blind", len(find(fst, ["FOUND-COLOR"])) == 5)
        expect("find needs every word", [s["change"]["id"] for s in find(fst, ["trigger", "bad.py"])] == ["c2"])
        expect("find carries the closing verdict", find(fst, ["bad.py"])[0]["closed"] == "regressed")
        expect("find with no words matches nothing", not find(fst, []) and not find(fst, [" "]))

        # mints: added files no row names
        adds = [{"path": "03-skills/x/SKILL.md", "sha": "abc1234def", "date": "2026-01-01"},
                {"path": "09-tools/ok.py", "sha": "9999999aaa", "date": "2026-01-01"}]
        expect("no rows: every add is unledgered", len(unledgered([], adds)) == 2)
        expect("a row's sha prefix covers its commit's adds",
               [a["path"] for a in unledgered([route], adds)] == ["09-tools/ok.py"])
        expect("a path ref covers the file",
               not unledgered([route, {**chk_ok, "ref": "09-tools/ok.py"}], adds))
        expect("a fires path covers the file",
               [a["path"] for a in unledgered([{**fx, "ref": "0000000"}], adds)] == ["09-tools/ok.py"])
        expect("mint paths: skills, tools, knowledge; not fixtures or indexes",
               all(MINT_PATH.match(p) for p in ("03-skills/a/SKILL.md", "09-tools/a-b.py", "08-knowledge/r/x.md"))
               and not any(MINT_PATH.match(p) for p in ("09-tools/fixtures/a/b.py", "08-knowledge/_INDEX.md",
                                                        "03-skills/a/notes.md")))
        expect("no git: no adds, and the summary stays quiet", recent_adds(root) == [] and summary(root) is None)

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
    a.add_argument("--fires", nargs="+", metavar="PATH",
                   help="vault paths whose routing shows the change in use (dead test, session window)")
    a.add_argument("--window-sessions", type=int)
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
    f = sub.add_parser("find")
    f.add_argument("words", nargs="+")
    f.add_argument("--failed", action="store_true", help="only changes that regressed or came back dead")
    f.add_argument("--json", action="store_true")
    m = sub.add_parser("mints")
    m.add_argument("--days", type=int, default=MINT_WINDOW_DAYS)
    m.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    cmds = {"add": cmd_add, "list": cmd_list, "due": cmd_due, "check": cmd_check,
            "verdict": cmd_verdict, "validate": cmd_validate, "find": cmd_find, "mints": cmd_mints}
    if args.cmd not in cmds:
        ap.print_help()
        return 2
    return cmds[args.cmd](args, ROOT)


if __name__ == "__main__":
    sys.exit(main())
