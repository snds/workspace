#!/usr/bin/env python3
"""test_items.py — keep track of test items on every surface, and clear them when they go stale.

Sean, 2026-12-21: "If we use things like test items, we should keep track of them and plan to
clear them when the testing is either done or the effort that was using them gets stale. We can
always remake them if we resume a project."

A test item is anything made only to try something out. Mostly that is tracker items: a test
issue, label, project, cycle, milestone, view, board or webhook in Linear, GitHub, Jira or a tool
like them. It also covers other surfaces: a Figma test page, a scratch branch, a throwaway Artifact. Each one gets a line in 06-context/test-items.jsonl
the moment it is made, with how to remake it. The practice is
02-shared-references/test-items-practice.md.

The ledger is append-only JSONL (merge=union, so two machines never conflict). A later line for
the same id wins, so clearing an item appends a line instead of editing one.

An open item is **due to clear** when any of these is true:
  - its `clear_by` date has passed (default: 30 days after it was made);
  - its project's README status is paused, done or archived (the effort ended);
  - its project's baton has not changed for 21 days (the effort went stale; same rule as upkeep).

  test_items.py add --what "…" --surface figma --where URL --project 19-workspace-brain \\
                    --remake "…" [--clear-when "…"] [--clear-by YYYY-MM-DD] [--made-by "…"]
  test_items.py list [--due] [--json]     every open item; --due only the ones to clear now
  test_items.py clear ID --how deleted|kept|gone [--note "…"]
  test_items.py extend ID --clear-by YYYY-MM-DD   still testing: push the date out
  test_items.py done ID                    the test finished early: due now, so the next sweep retires it
  test_items.py sweep [--dry-run] [--json] every tracker in test-item-trackers.json: log marked items
                                          nobody logged, close out the ones gone, retire the due ones
  test_items.py --check                   validate the ledger and the tracker config (CI)
  test_items.py --self-test

The sweep needs no agent. The nightly upkeep runs it, and so can any scheduler on any machine (or a
GitHub Actions schedule). For each tracker whose token is set, it:
  1. finds every open item labelled `test-item` and logs any the ledger is missing;
  2. closes out ledger items that are no longer open there (`gone`);
  3. retires each due item with a reversible action (Linear canceled, GitHub close as not planned,
     Jira label), when the tracker has auto_retire on, and records it (`retired`).
Surfaces with no adapter keep the ledger date and the card line; a person or an agent clears them.
Hard deletes are never automatic: they can't be undone, so they stay Sean's call.

Stdlib only; Python 3.9+; runs the same on macOS, Windows and Linux.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "06-context" / "test-items.jsonl"

# Project trackers first (Sean's main ask: Linear, GitHub, Jira and the like), then the other
# surfaces where test items also turn up.
SURFACES = (
    "linear", "github", "jira", "asana", "notion", "trello", "clickup", "monday", "other-tracker",
    "figma", "git-branch", "claude-artifact", "claude-doc", "google-drive", "google-calendar",
    "gmail", "slack", "home-assistant", "cloud", "local-file", "device", "other",
)
STATUSES = ("open", "cleared")
# deleted = removed for good; retired = closed or archived by the sweep (reversible);
# kept = now a real item, not a test; gone = already closed or removed somewhere else.
HOWS = ("deleted", "retired", "kept", "gone")
REQUIRED = ("id", "status", "what", "surface", "where", "project", "remake", "made_by", "date", "clear_by")
DEFAULT_LIFE_DAYS = 30
STALE_DAYS = 21  # matches upkeep.py's stale-baton rule
QUIET_STATUSES = {"paused", "done", "archived", "complete", "completed", "retired"}
NO_PROJECT = "none"


# --- reading the ledger ---------------------------------------------------------------------

def load(path: Path = FILE) -> tuple[Dict[str, dict], List[str]]:
    """The current state of every item (a later line for the same id wins), and every problem."""
    items: Dict[str, dict] = {}
    problems: List[str] = []
    if not path.exists():
        return items, problems
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append(f"line {n}: not JSON ({e.msg})")
            continue
        if not isinstance(row, dict):
            problems.append(f"line {n}: not an object")
            continue
        # A clear line may carry only id/status/cleared/how; it inherits the rest from the open line.
        base = items.get(str(row.get("id", "")), {})
        merged = {**base, **row}
        missing = [f for f in REQUIRED if merged.get(f) in ("", None)]
        if missing:
            problems.append(f"line {n}: missing {', '.join(missing)}")
            continue
        problem = _row_problem(merged)
        if problem:
            problems.append(f"line {n}: {problem}")
            continue
        merged["_line"] = n
        items[merged["id"]] = merged
    return items, problems


def _row_problem(r: dict) -> Optional[str]:
    if not re.fullmatch(r"t-\d{8}-[a-z0-9-]{2,40}", str(r["id"])):
        return "id must look like t-YYYYMMDD-short-name"
    if r["status"] not in STATUSES:
        return f"status must be one of {', '.join(STATUSES)}"
    if r["surface"] not in SURFACES:
        return f"surface must be one of {', '.join(SURFACES)}"
    for f in ("date", "clear_by") + (("cleared",) if r["status"] == "cleared" else ()):
        try:
            dt.date.fromisoformat(str(r.get(f)))
        except ValueError:
            return f"{f} is not a date (YYYY-MM-DD)"
    if r["status"] == "cleared" and r.get("how") not in HOWS:
        return f"a cleared item needs how: {', '.join(HOWS)}"
    if str(r.get("context", "personal")) != "personal":
        # Standing rule: employer content never lands in this workspace. Track employer test items
        # in the employer's own tracker (see the practice doc).
        return "only personal test items go here; track employer ones in the employer's tracker"
    return None


# --- deciding what is due -------------------------------------------------------------------

def _readme_status(project: Path) -> str:
    try:
        head = (project / "README.md").read_text(encoding="utf-8")[:2000]
    except OSError:
        return ""
    m = re.search(r"^status:\s*([A-Za-z-]+)", head, re.MULTILINE)
    return m.group(1).lower() if m else ""


def _baton_age_days(root: Path, project: Path, now: float) -> Optional[float]:
    """Days since the project's baton last changed (newest of last commit and file time)."""
    baton = project / "SESSION-STATE.md"
    if not baton.exists():
        return None
    newest = int(baton.stat().st_mtime)
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%ct", "--", str(baton.relative_to(root))],
                             cwd=root, capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip().isdigit():
            # A fresh clone stamps every file with today's time, so trust the commit when there is one.
            st = subprocess.run(["git", "status", "--porcelain", "--", str(baton.relative_to(root))],
                                cwd=root, capture_output=True, text=True, timeout=10)
            committed = int(out.stdout.strip())
            newest = newest if st.stdout.strip() else committed
    except (OSError, subprocess.SubprocessError):
        pass
    return (now - newest) / 86400


def due_reason(item: dict, root: Path = ROOT, today: Optional[dt.date] = None,
               now: Optional[float] = None) -> Optional[str]:
    """Why an open item should be cleared now, or None if it can stay."""
    if item["status"] != "open":
        return None
    today = today or dt.date.today()
    now = time.time() if now is None else now
    if dt.date.fromisoformat(item["clear_by"]) < today:
        return f"past its clear-by date ({item['clear_by']})"
    if item["project"] != NO_PROJECT:
        project = root / "07-projects" / item["project"]
        if not project.is_dir():
            return f"its project {item['project']} is gone"
        status = _readme_status(project)
        if status in QUIET_STATUSES:
            return f"its project is {status}"
        age = _baton_age_days(root, project, now)
        if age is not None and age > STALE_DAYS:
            return f"its project has been quiet for {int(age)} days"
    return None


def due(root: Path = ROOT, path: Optional[Path] = None, today: Optional[dt.date] = None,
        now: Optional[float] = None) -> List[dict]:
    items, _ = load(path or root / "06-context" / "test-items.jsonl")
    out = []
    for it in items.values():
        why = due_reason(it, root, today, now)
        if why:
            out.append({**it, "_why": why})
    return out


# --- writing --------------------------------------------------------------------------------

def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s[:40].rstrip("-") or "item") if len(s) >= 2 else "item"


def _append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def add(path: Path, *, what: str, surface: str, where: str, project: str, remake: str,
        made_by: str, clear_when: str = "", clear_by: str = "", today: Optional[dt.date] = None) -> dict:
    today = today or dt.date.today()
    items, _ = load(path)
    base = f"t-{today.strftime('%Y%m%d')}-{_slug(what)}"
    iid, k = base, 2
    while iid in items:
        iid, k = f"{base[:46]}-{k}", k + 1
    row = {"id": iid, "status": "open", "what": what, "surface": surface, "where": where,
           "project": project or NO_PROJECT, "remake": remake, "made_by": made_by,
           "date": today.isoformat(),
           "clear_by": clear_by or (today + dt.timedelta(days=DEFAULT_LIFE_DAYS)).isoformat(),
           "clear_when": clear_when}
    problem = _row_problem(row)
    if problem:
        raise ValueError(problem)
    _append(path, row)
    return row


def clear(path: Path, iid: str, how: str, note: str = "", today: Optional[dt.date] = None) -> dict:
    items, _ = load(path)
    if iid not in items:
        raise KeyError(f"no test item {iid}")
    if how not in HOWS:
        raise ValueError(f"how must be one of {', '.join(HOWS)}")
    row = {"id": iid, "status": "cleared", "how": how,
           "cleared": (today or dt.date.today()).isoformat(), "note": note}
    _append(path, row)
    return {**items[iid], **row}


def extend(path: Path, iid: str, clear_by: str) -> dict:
    items, _ = load(path)
    if iid not in items or items[iid]["status"] != "open":
        raise KeyError(f"no open test item {iid}")
    dt.date.fromisoformat(clear_by)
    row = {"id": iid, "status": "open", "clear_by": clear_by}
    _append(path, row)
    return {**items[iid], **row}


# --- the sweep -----------------------------------------------------------------------------

def _record(path: Path, row: dict) -> None:
    _append(path, row)


SECRETS_FILE = Path.home() / ".config" / "snds-workspace" / "secrets" / "test-items.env"


def tracker_env(path: Path = SECRETS_FILE) -> Dict[str, str]:
    """The process environment, plus KEY=VALUE lines from a private file outside the repo.

    A timer (launchd, Task Scheduler, cron) starts with no shell profile, so tokens can live in
    ~/.config/snds-workspace/secrets/test-items.env instead. The environment wins over the file.
    """
    env: Dict[str, str] = {}
    try:
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    env.update(os.environ)
    return env


COVER_HOURS = 20  # a tracker another device swept ok this recently is skipped here


def _candidates(t: dict) -> List[dict]:
    """The tracker's sign-ins, in order. `via` lists alternatives; each inherits the entry's fields."""
    base = {k: v for k, v in t.items() if k != "via"}
    return [{**base, **v} for v in t["via"]] if t.get("via") else [base]


def sweep(root: Path = ROOT, *, config: Optional[dict] = None, env: Optional[Dict[str, str]] = None,
          dry_run: bool = False, today: Optional[dt.date] = None, now: Optional[float] = None,
          force: bool = False, device: Optional[str] = None) -> dict:
    """One pass over every enabled tracker. Never raises for a tracker problem: it reports it.

    Platform independent: each tracker tries its sign-ins in order (`via`) and uses the first one
    this device has. A tracker that any device swept ok in the last COVER_HOURS is skipped
    (06-context/job-runs.jsonl, via job_runs.py), so whichever device is on covers it.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import job_runs as jr
    import test_item_trackers as tt

    runs = root / "06-context" / "job-runs.jsonl"
    device = device or jr.current_device(root)

    path = root / "06-context" / "test-items.jsonl"
    today = today or dt.date.today()
    env = tracker_env() if env is None else env
    cfg = config if config is not None else tt.load_config(root / "02-shared-references" / "test-item-trackers.json")
    rep: dict = {"date": today.isoformat(), "dry_run": dry_run, "trackers": [], "due_left": []}
    bad = tt.config_problems(cfg)
    if bad:
        rep["config_problems"] = bad
        return rep
    label = cfg["label"]
    rep["device"] = device
    if jr.device_identity(device, root) in set(cfg.get("skip_device_identities") or []):
        rep["skipped_device"] = f"{device} is a work device; personal trackers aren't swept there"
        return rep
    for t in cfg.get("trackers") or []:
        if not t.get("enabled", True):
            continue
        tr = {"name": t["name"], "status": "ok", "found": 0, "added": [], "gone": [], "retired": [], "note": "",
              "via": ""}
        rep["trackers"].append(tr)
        job = f"test-items:{t['name']}"
        hit = None if (dry_run or force) else jr.ran_within(job, COVER_HOURS, runs, now)
        if hit:
            tr.update(status="covered", note=f"swept on {hit['device']} within {COVER_HOURS} h")
            continue
        found, notes = None, []
        for cand in _candidates(t):
            find, retire = tt.adapter(cand)
            try:
                found = find(cand, env, label)
                t_use = cand
                tr["via"] = cand.get("sign_in") or cand["adapter"]
                break
            except tt.NoToken as e:
                notes.append(f"{cand.get('sign_in') or cand['adapter']}: {e}")
            except tt.TrackerError as e:
                notes.append(f"{cand.get('sign_in') or cand['adapter']}: {e}")
                tr["status"] = "error"
        if found is None:
            if tr["status"] != "error":
                tr["status"] = "skipped"
            tr["note"] = "; ".join(notes)
            if not dry_run:
                _record_once(jr, runs, job, False, device, tr["note"], now)
            continue
        tr["status"] = "ok"
        t = t_use
        tr["found"] = len(found)
        items, _ = load(path)
        by_key = {i.get("key"): i for i in items.values() if i.get("tracker") == t["name"] and i.get("key")}
        by_url = {i["where"]: i for i in items.values()}
        surface = next((x for x in (t["name"], t["adapter"]) if x in SURFACES), "other-tracker")
        found_keys = set()
        for f in found:
            found_keys.add(f["key"])
            known = by_key.get(f["key"]) or by_url.get(f["url"])
            if known is None:
                tr["added"].append(f["url"])
                if not dry_run:
                    row = add(path, what=f["title"] or f["url"], surface=surface, where=f["url"],
                              project=NO_PROJECT, made_by=f"test-item sweep · {t['name']}",
                              remake=f"Found by the sweep, not logged by hand. Remake from its title: {f['title']}",
                              clear_when="", today=today)
                    _record(path, {"id": row["id"], "status": "open", "tracker": t["name"], "key": f["key"]})
            elif known.get("key") != f["key"] and not dry_run:
                # A hand-logged item: adopt it, so the sweep can tell later when it's gone.
                _record(path, {"id": known["id"], "status": known["status"], "tracker": t["name"], "key": f["key"]})
        items, _ = load(path)
        for it in list(items.values()):
            if it.get("tracker") != t["name"] or it["status"] != "open":
                continue
            if it.get("key") not in found_keys:
                tr["gone"].append(it["id"])
                if not dry_run:
                    clear(path, it["id"], "gone", f"no longer open and labelled {label} in {t['name']}", today)
                continue
            why = due_reason(it, root, today, now)
            if not why:
                continue
            if not t.get("auto_retire"):
                rep["due_left"].append({"id": it["id"], "where": it["where"], "why": why})
                continue
            if dry_run:
                tr["retired"].append(it["id"])
                continue
            try:
                done = retire(t, env, {"key": it["key"], "url": it["where"]})
            except tt.TrackerError as e:
                tr.update(status="error", note=f"retire {it['id']}: {e}")
                rep["due_left"].append({"id": it["id"], "where": it["where"], "why": why})
                continue
            clear(path, it["id"], "retired", f"{done} ({why})", today)
            tr["retired"].append(it["id"])
        if not dry_run and tr["status"] == "ok":
            jr.record(job, True, every_hours=24, via=tr["via"], device=device, path=runs, now=now)
    # Items no adapter reaches: they keep their date and the card line.
    swept = {t["name"] for t in cfg.get("trackers") or [] if t.get("enabled", True)}
    for it in due(root, path, today, now):
        if it.get("tracker") not in swept and it["id"] not in {d["id"] for d in rep["due_left"]}:
            rep["due_left"].append({"id": it["id"], "where": it["where"], "why": it["_why"]})
    return rep


def _record_once(jr, runs: Path, job: str, ok: bool, device: str, note: str, now: Optional[float]) -> None:
    """Record a failed try, but only once a day per device and job, so the record stays small."""
    rows, _ = jr.load(runs)
    t = time.time() if now is None else now
    day = time.strftime("%Y-%m-%d", time.localtime(t))
    for r in rows:
        if (r["job"] == job and r.get("device") == device and not r["ok"]
                and time.strftime("%Y-%m-%d", time.localtime(r["ts"])) == day):
            return
    jr.record(job, ok, every_hours=24, note=note, device=device, path=runs, now=t)


def sweep_notices(rep: dict) -> List[str]:
    """Card lines for a sweep report (upkeep shows them on the next session card)."""
    out = []
    if rep.get("config_problems"):
        out.append("Test-item sweep didn't run: " + "; ".join(rep["config_problems"][:2]) + ".")
    for t in rep.get("trackers") or []:
        if t["status"] == "error":
            out.append(f"Test-item sweep couldn't reach {t['name']}: {t['note']}.")
        bits = []
        if t["retired"]:
            bits.append(f"retired {len(t['retired'])}")
        if t["added"]:
            bits.append(f"logged {len(t['added'])} that nobody logged")
        if bits:
            out.append(f"Test items in {t['name']}: " + ", ".join(bits) + ". python3 09-tools/test_items.py list")
    if rep.get("due_left"):
        out.append(f"{len(rep['due_left'])} test item(s) due to clear by hand — python3 09-tools/test_items.py list --due")
    return out


# --- self-test ------------------------------------------------------------------------------

def shlex_quote(s: str) -> str:
    """Quote a path for the command adapter on this OS."""
    return shlex.quote(s) if os.name != "nt" else f'"{s}"'

def self_test() -> int:
    failures: List[str] = []

    def expect(name: str, ok: bool) -> None:
        if not ok:
            failures.append(name)

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        led = root / "06-context" / "test-items.jsonl"
        live = root / "07-projects" / "01-live"
        done = root / "07-projects" / "02-done"
        for p, status in ((live, "active"), (done, "done")):
            p.mkdir(parents=True)
            (p / "README.md").write_text(f"---\nstatus: {status}\n---\n", encoding="utf-8")
            (p / "SESSION-STATE.md").write_text("baton\n", encoding="utf-8")
        d0 = dt.date(2026, 12, 1)
        now0 = time.mktime(d0.timetuple())
        a = add(led, what="Figma test page", surface="figma", where="https://figma.com/x",
                project="01-live", remake="duplicate the template page", made_by="claude", today=d0)
        b = add(led, what="Figma test page", surface="figma", where="https://figma.com/y",
                project="02-done", remake="r", made_by="claude", today=d0)
        c = add(led, what="Scratch branch", surface="git-branch", where="claude/try-x",
                project="none", remake="git switch -c", made_by="claude", clear_by="2026-12-05", today=d0)
        expect("ids are dated slugs and stay unique", a["id"] == "t-20261201-figma-test-page"
               and b["id"] != a["id"])
        expect("clear_by defaults to 30 days", a["clear_by"] == "2026-12-31")
        os.utime(live / "SESSION-STATE.md", (now0, now0))
        reasons = {i["id"]: i["_why"] for i in due(root, led, dt.date(2026, 12, 3), now0 + 2 * 86400)}
        expect("a live, fresh item is not due", a["id"] not in reasons)
        expect("a done project's item is due", "done" in reasons.get(b["id"], ""))
        expect("a no-project item waits for its date", c["id"] not in reasons)
        reasons = {i["id"]: i["_why"] for i in due(root, led, dt.date(2026, 12, 30), now0 + 29 * 86400)}
        expect("a quiet project's item is due", "quiet" in reasons.get(a["id"], ""))
        expect("a no-project item is due past its date", "clear-by" in reasons.get(c["id"], ""))
        extend(led, a["id"], "2027-01-31")
        expect("extend moves the date and keeps the rest",
               load(led)[0][a["id"]]["clear_by"] == "2027-01-31" and load(led)[0][a["id"]]["what"] == a["what"])
        clear(led, c["id"], "deleted", "removed with git push --delete")
        items, problems = load(led)
        expect("a clear line inherits the rest and wins", items[c["id"]]["status"] == "cleared"
               and items[c["id"]]["remake"] == "git switch -c" and not problems)
        expect("a cleared item is never due",
               c["id"] not in {i["id"] for i in due(root, led, dt.date(2027, 6, 1))})
        for bad, why in (({"surface": "myspace"}, "bad surface"), ({"context": "employer"}, "employer row"),
                         ({"id": "nope"}, "bad id")):
            _append(led, {**a, **bad, "id": bad.get("id", "t-20261201-bad-row")})
        _append(led, {"id": a["id"], "status": "cleared", "cleared": "2026-12-02"})  # no how
        led.write_text(led.read_text(encoding="utf-8") + "not json\n", encoding="utf-8")
        _, problems = load(led)
        expect("bad surface, employer row, bad id, missing how and bad JSON are each a problem",
               len(problems) == 5)
        try:
            add(led, what="x", surface="nowhere", where="w", project="none", remake="r", made_by="m")
            expect("add refuses a bad surface", False)
        except ValueError:
            pass
        expect("no ledger means no items", load(root / "none.jsonl") == ({}, []))

    # The sweep, against a fake tracker run through the command adapter (any tool joins this way).
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "06-context").mkdir()
        (root / "07-projects").mkdir()
        led = root / "06-context" / "test-items.jsonl"
        state = root / "tracker.json"
        retired_log = root / "retired.txt"
        state.write_text(json.dumps([{"key": "A-1", "title": "[test] one", "url": "https://t.example/A-1"},
                                     {"key": "A-2", "title": "[test] two", "url": "https://t.example/A-2"}]))
        fake = root / "fake.py"
        fake.write_text("import json,sys\n"
                        f"p={str(state)!r}; r={str(retired_log)!r}\n"
                        "if sys.argv[1]=='find': print(open(p).read())\n"
                        "else: open(r,'a').write(sys.argv[2]+'\\n')\n", encoding="utf-8")
        py = shlex_quote(sys.executable)
        cfg = {"label": "test-item", "title_prefix": "[test]", "trackers": [
            {"name": "fake", "adapter": "command", "context": "personal", "auto_retire": True,
             "find": f"{py} {shlex_quote(str(fake))} find", "retire": f"{py} {shlex_quote(str(fake))} retire {{key}}"},
            {"name": "lin", "adapter": "linear", "context": "personal", "token_env": "NOPE_NOT_SET"}]}
        d0 = dt.date(2026, 12, 1)
        hand = add(led, what="[test] two", surface="other-tracker", where="https://t.example/A-2",
                   project="none", remake="by hand", made_by="me", today=d0)
        rep = sweep(root, config=cfg, env={}, force=True, today=d0)
        fake_rep = rep["trackers"][0]
        expect("sweep logs what nobody logged", fake_rep["added"] == ["https://t.example/A-1"])
        expect("sweep adopts a hand-logged item by its link", load(led)[0][hand["id"]].get("key") == "A-2")
        expect("a tracker with no token is skipped, not an error", rep["trackers"][1]["status"] == "skipped")
        state.write_text(json.dumps([{"key": "A-1", "title": "[test] one", "url": "https://t.example/A-1"}]))
        rep = sweep(root, config=cfg, env={}, force=True, today=d0 + dt.timedelta(days=1))
        expect("an item closed elsewhere is recorded gone", rep["trackers"][0]["gone"] == [hand["id"]])
        dry = sweep(root, config=cfg, env={}, force=True, today=d0 + dt.timedelta(days=40), dry_run=True)
        expect("a dry run retires nothing", dry["trackers"][0]["retired"] and not retired_log.exists())
        rep = sweep(root, config=cfg, env={}, force=True, today=d0 + dt.timedelta(days=40))
        expect("a due item is retired and recorded",
               rep["trackers"][0]["retired"] and retired_log.read_text().strip() == "A-1"
               and all(i["status"] == "cleared" for i in load(led)[0].values()))
        expect("a retired run makes a card line", any("retired 1" in n for n in sweep_notices(rep)))
        # The mcp adapter, through a fake MCPorter that answers like Linear's MCP server.
        mcp_state = root / "mcp.json"
        mcp_state.write_text(json.dumps({"issues": [
            {"id": "SNDS-9", "title": "[test] mcp", "url": "https://linear.example/SNDS-9", "statusType": "started"},
            {"id": "SNDS-8", "title": "[test] done", "url": "https://linear.example/SNDS-8", "statusType": "completed"}]}))
        fake_mcp = root / "fake_mcporter.py"
        fake_mcp.write_text("import json,sys\n"
                            f"p={str(mcp_state)!r}; r={str(retired_log)!r}\n"
                            "tool=sys.argv[2].rsplit('.',1)[1]; args=json.loads(sys.argv[sys.argv.index('--args')+1])\n"
                            "assert '--no-oauth' in sys.argv\n"
                            "if tool=='list_issues': print(json.dumps({'content':[{'type':'text','text':open(p).read()}]}))\n"
                            "else: open(r,'a').write(args['id']+':'+args['state']+'\\n'); print('{}')\n",
                            encoding="utf-8")
        mcp_cfg = {"label": "test-item", "title_prefix": "[test]", "trackers": [
            {"name": "lin-mcp", "adapter": "mcp", "context": "personal", "auto_retire": True,
             "mcp_cli": f"{py} {shlex_quote(str(fake_mcp))}", "server": "https://linear.example/mcp",
             "find_tool": "list_issues", "find_args": {"label": "{label}"}, "retire_tool": "save_issue",
             "retire_args": {"id": "{key}", "state": "canceled"}}]}
        rep = sweep(root, config=mcp_cfg, env={}, force=True, today=d0)
        expect("mcp finds open items and skips completed ones", rep["trackers"][0]["added"] == ["https://linear.example/SNDS-9"])
        rep = sweep(root, config=mcp_cfg, env={}, force=True, today=d0 + dt.timedelta(days=40))
        expect("mcp retires a due item with --no-oauth",
               rep["trackers"][0]["retired"] and "SNDS-9:canceled" in retired_log.read_text())
        nocli = sweep(root, config={**mcp_cfg, "trackers": [{**mcp_cfg["trackers"][0],
                      "mcp_cli": "definitely-not-a-real-cli-xyz"}]}, env={}, today=d0, force=True)
        expect("a missing MCP CLI is skipped, not an error", nocli["trackers"][0]["status"] == "skipped")
        # token_cmd: a CLI sign-in stands in for a key.
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import test_item_trackers as tt
        expect("token_cmd supplies a token when the variable is unset",
               tt._token({"token_env": "NOPE_X", "token_cmd": f"{py} -c \"print('tok')\""}, {}) == "tok")
        bad = sweep(root, config={**cfg, "trackers": [{**cfg["trackers"][0], "context": "employer"}]}, env={}, force=True)
        expect("an employer tracker is refused", bool(bad.get("config_problems")))
        # Whichever device is on: a tracker another device swept ok recently is skipped here.
        t_now = time.time()
        cov_cfg = {**cfg, "trackers": [{**cfg["trackers"][0], "name": "fresh"}]}
        cov = sweep(root, config=cov_cfg, env={}, device="enterprise-pc", now=t_now)
        cov2 = sweep(root, config=cov_cfg, env={}, device="personal-mbp", now=t_now + 3600)
        expect("a tracker swept on one device is covered on the next",
               cov["trackers"][0]["status"] == "ok" and cov2["trackers"][0]["status"] == "covered"
               and "enterprise-pc" in cov2["trackers"][0]["note"])
        # Whichever sign-in is available: via tries each in order.
        via_cfg = {"label": "test-item", "title_prefix": "[test]", "trackers": [
            {"name": "two-ways", "context": "personal", "adapter": "linear", "via": [
                {"sign_in": "mcp", "adapter": "mcp", "mcp_cli": "definitely-not-a-real-cli-xyz",
                 "server": "https://x.example/mcp", "find_tool": "f", "retire_tool": "r"},
                {"sign_in": "cli", "adapter": "command", "find": cfg["trackers"][0]["find"],
                 "retire": cfg["trackers"][0]["retire"]}]}]}
        vr = sweep(root, config=via_cfg, env={}, force=True, today=d0)
        expect("the first sign-in this device has is used", vr["trackers"][0]["status"] == "ok"
               and vr["trackers"][0]["via"] == "cli")
        # A work device never sweeps personal trackers.
        devs = root / "02-shared-references"
        devs.mkdir(exist_ok=True)
        (devs / "devices.json").write_text(json.dumps({"devices": [{"id": "work-x", "default_identity": "centric"}]}))
        wk = sweep(root, config={**cfg, "skip_device_identities": ["centric"]}, env={}, device="work-x", force=True)
        expect("a work device skips the sweep", bool(wk.get("skipped_device")) and not wk["trackers"])
    if failures:
        print("test_items self-test: FAIL — " + "; ".join(failures))
        return 1
    print("test_items self-test: ok")
    return 0


# --- command line ---------------------------------------------------------------------------

def _print_item(it: dict) -> None:
    why = f"  → clear: {it['_why']}" if it.get("_why") else ""
    print(f"{it['id']}  [{it['surface']}]  {it['what']} — {it['where']}  "
          f"(project {it['project']}, clear by {it['clear_by']}){why}")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="validate the ledger; exit 1 on a problem")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    a = sub.add_parser("add", help="record a test item the moment you make it")
    a.add_argument("--what", required=True)
    a.add_argument("--surface", required=True, choices=SURFACES)
    a.add_argument("--where", required=True, help="https link, path or name that finds it")
    a.add_argument("--project", default=NO_PROJECT, help="07-projects folder name, or none")
    a.add_argument("--remake", required=True, help="how to make it again")
    a.add_argument("--made-by", default="unknown", help="Agent · Surface · Machine")
    a.add_argument("--clear-when", default="", help="the test or event that ends its use")
    a.add_argument("--clear-by", default="", help=f"YYYY-MM-DD (default +{DEFAULT_LIFE_DAYS} days)")
    ls = sub.add_parser("list", help="open items")
    ls.add_argument("--due", action="store_true", help="only items to clear now")
    ls.add_argument("--json", action="store_true")
    c = sub.add_parser("clear", help="record that an item was cleared")
    c.add_argument("id")
    c.add_argument("--how", required=True, choices=HOWS)
    c.add_argument("--note", default="")
    dn = sub.add_parser("done", help="the test finished early: make it due now")
    dn.add_argument("id")
    sw = sub.add_parser("sweep", help="read every tracker; log, close out and retire test items")
    sw.add_argument("--dry-run", action="store_true", help="report only; write and retire nothing")
    sw.add_argument("--json", action="store_true")
    sw.add_argument("--force", action="store_true", help="sweep even trackers another device covered")
    e = sub.add_parser("extend", help="still testing: move an open item's clear-by date")
    e.add_argument("id")
    e.add_argument("--clear-by", required=True)
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.check:
        items, problems = load()
        for p in problems:
            print(f"✗ {FILE.relative_to(ROOT)} {p}")
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import test_item_trackers as tt
        try:
            for p in tt.config_problems(tt.load_config()):
                problems.append(p)
                print(f"✗ {tt.CONFIG.relative_to(ROOT)} {p}")
        except tt.TrackerError as e:
            problems.append(str(e))
            print(f"✗ {e}")
        open_n = sum(1 for i in items.values() if i["status"] == "open")
        print(f"test items: {len(items)} item(s), {open_n} open, {len(problems)} problem(s)")
        return 1 if problems else 0
    if args.cmd == "add":
        try:
            row = add(FILE, what=args.what, surface=args.surface, where=args.where, project=args.project,
                      remake=args.remake, made_by=args.made_by, clear_when=args.clear_when,
                      clear_by=args.clear_by)
        except ValueError as e:
            print(f"✗ {e}")
            return 1
        print(f"recorded {row['id']} (clear by {row['clear_by']})")
        return 0
    if args.cmd == "clear":
        try:
            row = clear(FILE, args.id, args.how, args.note)
        except (KeyError, ValueError) as e:
            print(f"✗ {e}")
            return 1
        print(f"cleared {row['id']} ({row['how']}). Remake: {row['remake']}")
        return 0
    if args.cmd == "sweep":
        rep = sweep(dry_run=args.dry_run, force=args.force)
        rep["notices"] = sweep_notices(rep)
        if args.json:
            print(json.dumps(rep, indent=2))
        else:
            for t in rep["trackers"]:
                print(f"{t['name']:<16} {t['status']:<8} found {t['found']}, logged {len(t['added'])}, "
                      f"gone {len(t['gone'])}, retired {len(t['retired'])}" + (f" via {t['via']}" if t["via"] else "")
                      + (f" — {t['note']}" if t["note"] else ""))
            if rep.get("skipped_device"):
                print(rep["skipped_device"])
            for d in rep["due_left"]:
                print(f"due by hand: {d['id']} {d['where']} ({d['why']})")
            for p in rep.get("config_problems") or []:
                print(f"✗ config: {p}")
        return 1 if rep.get("config_problems") or any(t["status"] == "error" for t in rep["trackers"]) else 0
    if args.cmd == "done":
        try:
            row = extend(FILE, args.id, (dt.date.today() - dt.timedelta(days=1)).isoformat())
        except (KeyError, ValueError) as e:
            print(f"✗ {e}")
            return 1
        print(f"{row['id']} is due now; the next sweep retires it (or clear it by hand)")
        return 0
    if args.cmd == "extend":
        try:
            row = extend(FILE, args.id, args.clear_by)
        except (KeyError, ValueError) as e:
            print(f"✗ {e}")
            return 1
        print(f"{row['id']} now clears by {row['clear_by']}")
        return 0
    # list (also the default)
    rows = due() if getattr(args, "due", False) else [
        {**i, "_why": due_reason(i) or ""} for i in load()[0].values() if i["status"] == "open"]
    if getattr(args, "json", False):
        print(json.dumps([{k: v for k, v in r.items() if k != "_line"} for r in rows], indent=2))
        return 0
    if not rows:
        print("no open test items" if not getattr(args, "due", False) else "no test items due to clear")
    for r in rows:
        _print_item(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
