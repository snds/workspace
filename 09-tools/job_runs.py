#!/usr/bin/env python3
"""job_runs.py — run a recurring job on whichever device is on, with whatever sign-in it has.

Sean, 2026-12-21: checks must be platform independent (Windows too), use whichever sign-in is
available, run on whichever device is available, and be mechanical rather than an agent.

One shared mechanism for every recurring job (the test-item sweep first; local CI and others can
reuse it):

  1. **Which device am I?** `profile_resolve.current_device()` against
     02-shared-references/devices.json (`unknown` or `cloud` when it isn't a declared machine).
  2. **Has any device done this lately?** 06-context/job-runs.jsonl is an append-only record
     (merge=union): one row per run, `{job, device, ts, ok, every_hours, via, note}`; every_hours 0
     marks an event job, such as local CI after a push, which is never overdue. Every device
     sees every other device's runs after a pull, so a device that is on skips a job another device
     already covered, and the session card can say when no device has covered one in time.
  3. **Run it on a schedule, on any OS.** `schedule install` writes a small wrapper script and
     registers it with the OS's own scheduler: Task Scheduler on Windows, launchd on macOS, cron
     on Linux. No agent, no service, no daemon.

  job_runs.py run --job NAME --every-hours 20 [--commit PATH ...] -- <command …>
      Pull (fast-forward only, best effort), skip if any device ran NAME within the window, run the
      command, record the run, commit only the named paths plus the record, push (fast-forward only).
  job_runs.py record --job NAME --ok|--failed [--every-hours N] [--via TEXT] [--note TEXT]
  job_runs.py status [--json]            last run of every job, and the overdue ones
  job_runs.py schedule install --job NAME --at HH:MM [--every-hours N] [--commit PATH …] -- <cmd …>
  job_runs.py schedule remove --job NAME
  job_runs.py schedule show --job NAME   print what install would register, change nothing
  job_runs.py --check | --self-test

Stdlib only; Python 3.9+; macOS, Windows and Linux.
"""
from __future__ import annotations

import argparse
import json
import platform
import re
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
RECORD = ROOT / "06-context" / "job-runs.jsonl"
JOBS_DIR = Path.home() / ".config" / "snds-workspace" / "jobs"
GRACE = 1.5  # a job is overdue when no device ran it ok within every_hours × GRACE
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9:._-]{1,60}$")


# --- which device ---------------------------------------------------------------------------

def current_device(root: Path = ROOT) -> str:
    try:
        sys.path.insert(0, str(root / "09-tools"))
        import profile_resolve as pr
        return str(pr.current_device(root=root).get("id") or "unknown")
    except Exception:  # noqa: BLE001 — never block a job on device lookup
        return "unknown"


def device_identity(device_id: str, root: Path = ROOT) -> str:
    """The device's declared default identity (snds, centric, …), or '' when unknown."""
    try:
        data = json.loads((root / "02-shared-references" / "devices.json").read_text(encoding="utf-8"))
        for d in data.get("devices") or []:
            if d.get("id") == device_id:
                return str(d.get("default_identity") or "")
    except (OSError, ValueError, AttributeError):
        pass
    return ""


# --- the shared run record ------------------------------------------------------------------

def load(path: Path = RECORD) -> tuple[List[dict], List[str]]:
    rows: List[dict] = []
    problems: List[str] = []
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
        if not isinstance(row, dict) or not NAME_RE.match(str(row.get("job", ""))):
            problems.append(f"line {n}: job must be a short lowercase name")
            continue
        if not isinstance(row.get("ts"), int) or not isinstance(row.get("ok"), bool):
            problems.append(f"line {n}: needs ts (epoch seconds) and ok (true/false)")
            continue
        rows.append(row)
    return rows, problems


def record(job: str, ok: bool, *, every_hours: float = 24, via: str = "", note: str = "",
           device: Optional[str] = None, path: Path = RECORD, now: Optional[float] = None) -> dict:
    if not NAME_RE.match(job):
        raise ValueError("job must be a short lowercase name")
    row = {"job": job, "device": device or current_device(), "ts": int(now if now is not None else time.time()),
           "ok": ok, "every_hours": every_hours, "via": via, "note": note[:200]}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def last_ok(job: str, path: Path = RECORD) -> Optional[dict]:
    rows, _ = load(path)
    oks = [r for r in rows if r["job"] == job and r["ok"]]
    return max(oks, key=lambda r: r["ts"]) if oks else None


def ran_within(job: str, hours: float, path: Path = RECORD, now: Optional[float] = None) -> Optional[dict]:
    """The latest ok run of `job` on any device within `hours`, or None."""
    r = last_ok(job, path)
    now = time.time() if now is None else now
    return r if r and now - r["ts"] < hours * 3600 else None


def status(path: Path = RECORD, now: Optional[float] = None) -> List[dict]:
    """One row per job: its last ok run, its last attempt, and whether it is overdue."""
    rows, _ = load(path)
    now = time.time() if now is None else now
    out = []
    for job in sorted({r["job"] for r in rows}):
        mine = [r for r in rows if r["job"] == job]
        latest = max(mine, key=lambda r: r["ts"])
        ok = [r for r in mine if r["ok"]]
        good = max(ok, key=lambda r: r["ts"]) if ok else None
        raw = latest.get("every_hours")
        every = float(raw if raw is not None else 24)
        age_h = (now - good["ts"]) / 3600 if good else None
        # every_hours 0 marks an event job (local CI runs per push, not on a clock): never overdue.
        out.append({"job": job, "every_hours": every, "last_ok": good, "last_try": latest,
                    "overdue": every > 0 and (age_h is None or age_h > every * GRACE), "age_hours": age_h})
    return out


def overdue_notices(path: Path = RECORD, now: Optional[float] = None) -> List[str]:
    """Card lines: jobs no device has run in time, with why the last try didn't run."""
    out = []
    for s in status(path, now):
        if not s["overdue"]:
            continue
        when = f"{int(s['age_hours'] // 24)} days" if s["age_hours"] is not None else "ever"
        why = s["last_try"].get("note") if not s["last_try"]["ok"] else ""
        out.append(f"{s['job']}: no device has run it ok for {when}" + (f" (last try: {why})" if why else "")
                   + ". python3 09-tools/job_runs.py status")
    return out


# --- run a job ------------------------------------------------------------------------------

def _git(root: Path, *args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        return 2, type(e).__name__
    return p.returncode, (p.stdout if p.returncode == 0 else p.stderr).strip()


def _on_clean_main(root: Path) -> bool:
    rc, br = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    rc2, st = _git(root, "status", "--porcelain", "--untracked-files=no")
    return rc == 0 and br == "main" and rc2 == 0 and not st.strip()


def run_job(job: str, cmd: List[str], *, every_hours: float, commit: List[str], root: Path = ROOT,
            sync: bool = True, force: bool = False) -> dict:
    rep: Dict[str, object] = {"job": job, "device": current_device(root)}
    synced = sync and _on_clean_main(root)
    if synced:
        _git(root, "pull", "--ff-only", "-q", "origin", "main")
    recent = None if force else ran_within(job, every_hours * 0.9, root / "06-context" / "job-runs.jsonl")
    if recent:
        rep.update(skipped=True, note=f"ran on {recent['device']} at {time.strftime('%Y-%m-%d %H:%M', time.localtime(recent['ts']))}")
        return rep
    if cmd and Path(cmd[0]).name.lower() in ("python", "python3", "py", "python.exe", "python3.exe", "py.exe"):
        cmd = [sys.executable, *cmd[1:]]  # the same Python on every OS, whatever PATH holds
    try:
        p = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True, timeout=1800)
        ok, tail = p.returncode == 0, (p.stderr or p.stdout or "").strip().splitlines()[-1:] or [""]
    except (OSError, subprocess.SubprocessError) as e:
        ok, tail = False, [type(e).__name__]
    rep.update(skipped=False, ok=ok, note="" if ok else tail[0][:200])
    record(job, ok, every_hours=every_hours, note=str(rep["note"]), device=str(rep["device"]),
           path=root / "06-context" / "job-runs.jsonl")
    if synced:
        paths = [*commit, "06-context/job-runs.jsonl"]
        _git(root, "add", "--", *paths)
        rc, _ = _git(root, "commit", "-q", "-m", f"{job}: scheduled run on {rep['device']}", "--", *paths)
        if rc == 0:
            rc_p, msg = _git(root, "push", "-q", "origin", "HEAD:main")
            rep["pushed"] = rc_p == 0
            if rc_p != 0:
                rep["push_note"] = msg[:160]
    return rep


# --- schedule on any OS ---------------------------------------------------------------------

def _os() -> str:
    s = platform.system().lower()
    return "windows" if s.startswith("win") else "macos" if s == "darwin" else "linux"


def plan_schedule(job: str, at: str, cmd: List[str], *, every_hours: float, commit: List[str],
                  os_name: Optional[str] = None, jobs_dir: Path = JOBS_DIR, root: Path = ROOT,
                  python: str = sys.executable) -> dict:
    """What `schedule install` would write and run. Pure: it touches nothing."""
    if not NAME_RE.match(job):
        raise ValueError("job must be a short lowercase name")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", at):
        raise ValueError("--at must be HH:MM (24-hour)")
    os_name = os_name or _os()
    safe = job.replace(":", "-")
    me = str(root / "09-tools" / "job_runs.py")
    args = ["run", "--job", job, "--every-hours", str(every_hours)]
    for c in commit:
        args += ["--commit", c]
    hh, mm = at.split(":")
    if os_name == "windows":
        script = jobs_dir / f"{safe}.cmd"
        line = subprocess.list2cmdline([python, me, *args, "--", *cmd])
        body = f'@echo off\r\ncd /d "{root}"\r\n{line}\r\n'
        register = ["schtasks", "/Create", "/F", "/SC", "DAILY", "/ST", at, "/TN", f"Workspace\\{safe}", "/TR", f'"{script}"']
        unregister = ["schtasks", "/Delete", "/F", "/TN", f"Workspace\\{safe}"]
        return {"os": os_name, "script": script, "body": body, "register": register, "unregister": unregister}
    script = jobs_dir / f"{safe}.sh"
    line = " ".join(shlex.quote(a) for a in [python, me, *args, "--", *cmd])
    body = f"#!/bin/sh\ncd {shlex.quote(str(root))} || exit 2\nexec {line}\n"
    if os_name == "macos":
        label = f"design.snds.job.{safe}"
        plist = Path.home() / "Library" / "LaunchAgents" / f"{label}.plist"
        plist_body = ("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
                      "<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" "
                      "\"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">\n<plist version=\"1.0\"><dict>\n"
                      f"<key>Label</key><string>{label}</string>\n"
                      f"<key>ProgramArguments</key><array><string>/bin/sh</string><string>{script}</string></array>\n"
                      f"<key>StartCalendarInterval</key><dict><key>Hour</key><integer>{int(hh)}</integer>"
                      f"<key>Minute</key><integer>{int(mm)}</integer></dict>\n"
                      "</dict></plist>\n")
        return {"os": os_name, "script": script, "body": body, "plist": plist, "plist_body": plist_body,
                "register": ["launchctl", "load", "-w", str(plist)],
                "unregister": ["launchctl", "unload", "-w", str(plist)]}
    cron = f"{int(mm)} {int(hh)} * * * /bin/sh {shlex.quote(str(script))}  # workspace-job:{safe}"
    return {"os": os_name, "script": script, "body": body, "cron_line": cron, "marker": f"# workspace-job:{safe}"}


def install_schedule(plan: dict) -> str:
    script: Path = plan["script"]
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text(plan["body"], encoding="utf-8", newline="")
    if plan["os"] != "windows":
        script.chmod(0o700)
    if plan["os"] == "macos":
        plan["plist"].parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(plan["unregister"], capture_output=True)
        plan["plist"].write_text(plan["plist_body"], encoding="utf-8")
    if plan["os"] == "linux":
        cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        lines = [ln for ln in (cur.stdout if cur.returncode == 0 else "").splitlines() if plan["marker"] not in ln]
        p = subprocess.run(["crontab", "-"], input="\n".join([*lines, plan["cron_line"]]) + "\n", text=True,
                           capture_output=True)
        return "installed in crontab" if p.returncode == 0 else f"crontab refused: {p.stderr.strip()[:120]}"
    p = subprocess.run(plan["register"], capture_output=True, text=True)
    return "installed" if p.returncode == 0 else f"scheduler refused: {(p.stderr or p.stdout).strip()[:160]}"


def remove_schedule(plan: dict) -> str:
    if plan["os"] == "linux":
        cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        lines = [ln for ln in (cur.stdout if cur.returncode == 0 else "").splitlines() if plan["marker"] not in ln]
        subprocess.run(["crontab", "-"], input="\n".join(lines) + "\n", text=True, capture_output=True)
    else:
        subprocess.run(plan["unregister"], capture_output=True)
        if plan["os"] == "macos" and plan["plist"].exists():
            plan["plist"].unlink()
    if plan["script"].exists():
        plan["script"].unlink()
    return "removed"


# --- self-test ------------------------------------------------------------------------------

def self_test() -> int:
    fails: List[str] = []

    def expect(name: str, ok: bool) -> None:
        if not ok:
            fails.append(name)

    with tempfile.TemporaryDirectory() as td:
        rec = Path(td) / "runs.jsonl"
        t0 = 1_800_000_000
        record("test-items:linear", False, every_hours=24, note="not signed in", device="enterprise-pc", path=rec, now=t0)
        expect("a failed try is not coverage", ran_within("test-items:linear", 24, rec, t0 + 60) is None)
        record("test-items:linear", True, every_hours=24, via="mcp", device="personal-mbp", path=rec, now=t0 + 120)
        hit = ran_within("test-items:linear", 24, rec, t0 + 3600)
        expect("another device's ok run covers the window", bool(hit) and hit["device"] == "personal-mbp")
        expect("not overdue just after a run", overdue_notices(rec, t0 + 3600) == [])
        late = overdue_notices(rec, t0 + 3 * 86400)
        expect("overdue after 1.5× its interval, naming the job", len(late) == 1 and "test-items:linear" in late[0])
        record("test-items:github", False, every_hours=24, note="gh not signed in", device="enterprise-pc", path=rec, now=t0)
        record("local-ci", False, every_hours=0, via="pre-push", device="personal-mbp", path=rec, now=t0 - 90 * 86400)
        expect("an event job (every_hours 0) is never overdue",
               not any(x["job"] == "local-ci" and x["overdue"] for x in status(rec, t0)))
        never = [n for n in overdue_notices(rec, t0 + 60) if "github" in n]
        expect("a job never run ok is overdue and says why", bool(never) and "gh not signed in" in never[0])
        rec.write_text(rec.read_text() + "not json\n" + json.dumps({"job": "Bad Name", "ts": 1, "ok": True}) + "\n")
        expect("bad lines are problems", len(load(rec)[1]) == 2)
        try:
            record("No Good", True, path=rec)
            expect("a bad job name is refused", False)
        except ValueError:
            pass
        # schedule plans for each OS, touching nothing
        cmd = ["python3", "09-tools/test_items.py", "sweep"]
        for osn in ("windows", "macos", "linux"):
            p = plan_schedule("test-items-sweep", "03:45", cmd, every_hours=20, commit=["06-context/test-items.jsonl"],
                              os_name=osn, jobs_dir=Path(td) / "jobs", root=Path(td))
            expect(f"{osn} plan runs job_runs.py run with the job and its command",
                   "job_runs.py" in p["body"] and "test-items-sweep" in p["body"] and "sweep" in p["body"])
        w = plan_schedule("test-items-sweep", "03:45", cmd, every_hours=20, commit=[], os_name="windows",
                          jobs_dir=Path(td) / "jobs", root=Path(td))
        expect("windows uses Task Scheduler daily at the time", w["register"][:2] == ["schtasks", "/Create"]
               and "03:45" in w["register"] and str(w["script"]).endswith(".cmd"))
        m = plan_schedule("x-job", "07:05", cmd, every_hours=24, commit=[], os_name="macos", jobs_dir=Path(td))
        expect("macos uses a launchd calendar interval", "<integer>7</integer>" in m["plist_body"]
               and "<integer>5</integer>" in m["plist_body"])
        lx = plan_schedule("x-job", "07:05", cmd, every_hours=24, commit=[], os_name="linux", jobs_dir=Path(td))
        expect("linux uses a marked crontab line", lx["cron_line"].startswith("5 7 * * *") and lx["marker"] in lx["cron_line"])
        try:
            plan_schedule("x-job", "7pm", cmd, every_hours=24, commit=[], os_name="linux")
            expect("a bad time is refused", False)
        except ValueError:
            pass
        # run_job end to end, without git sync: skip when covered, record when run
        root = Path(td) / "ws"
        (root / "06-context").mkdir(parents=True)
        r1 = run_job("demo-job", [sys.executable, "-c", "print('hi')"], every_hours=24, commit=[], root=root, sync=False)
        r2 = run_job("demo-job", [sys.executable, "-c", "print('hi')"], every_hours=24, commit=[], root=root, sync=False)
        expect("a run records ok, and the next one skips", r1.get("ok") is True and r2.get("skipped") is True)
        r3 = run_job("fail-job", [sys.executable, "-c", "import sys; sys.exit(3)"], every_hours=24, commit=[],
                     root=root, sync=False)
        expect("a failing command records not ok", r3.get("ok") is False and not last_ok("fail-job", root / "06-context" / "job-runs.jsonl"))
    if fails:
        print("job_runs self-test: FAIL — " + "; ".join(fails))
        return 1
    print("job_runs self-test: ok")
    return 0


# --- command line ---------------------------------------------------------------------------

def _split_cmd(argv: List[str]) -> tuple[List[str], List[str]]:
    if "--" in argv:
        i = argv.index("--")
        return argv[:i], argv[i + 1:]
    return argv, []


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    own, cmd = _split_cmd(argv)
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run")
    r.add_argument("--job", required=True)
    r.add_argument("--every-hours", type=float, default=24)
    r.add_argument("--commit", action="append", default=[])
    r.add_argument("--no-sync", action="store_true", help="don't pull, commit or push")
    r.add_argument("--force", action="store_true", help="run even if another device covered it")
    rc = sub.add_parser("record")
    rc.add_argument("--job", required=True)
    g = rc.add_mutually_exclusive_group(required=True)
    g.add_argument("--ok", action="store_true")
    g.add_argument("--failed", action="store_true")
    rc.add_argument("--every-hours", type=float, default=24)
    rc.add_argument("--via", default="")
    rc.add_argument("--note", default="")
    st = sub.add_parser("status")
    st.add_argument("--json", action="store_true")
    sc = sub.add_parser("schedule")
    sc.add_argument("action", choices=("install", "remove", "show"))
    sc.add_argument("--job", required=True)
    sc.add_argument("--at", default="03:45")
    sc.add_argument("--every-hours", type=float, default=20)
    sc.add_argument("--commit", action="append", default=[])
    a = ap.parse_args(own)

    if a.self_test:
        return self_test()
    if a.check:
        rows, problems = load()
        for p in problems:
            print(f"✗ {RECORD.relative_to(ROOT)} {p}")
        print(f"job runs: {len(rows)} row(s), {len(problems)} problem(s)")
        return 1 if problems else 0
    if a.cmd == "run":
        if not cmd:
            print("✗ give the command after --")
            return 2
        rep = run_job(a.job, cmd, every_hours=a.every_hours, commit=a.commit, sync=not a.no_sync, force=a.force)
        print(json.dumps(rep))
        return 0 if rep.get("skipped") or rep.get("ok") else 1
    if a.cmd == "record":
        print(json.dumps(record(a.job, a.ok, every_hours=a.every_hours, via=a.via, note=a.note)))
        return 0
    if a.cmd == "status":
        rows = status()
        if a.json:
            print(json.dumps(rows, indent=2))
            return 0
        for s in rows:
            good = s["last_ok"]
            where = f"{good['device']} {time.strftime('%Y-%m-%d %H:%M', time.localtime(good['ts']))}" if good else "never"
            print(f"{s['job']:<28} every {s['every_hours']:g} h · last ok {where}" + ("  ← overdue" if s["overdue"] else ""))
        if not rows:
            print("no job runs recorded yet")
        return 0
    if a.cmd == "schedule":
        if a.action != "remove" and not cmd:
            print("✗ give the command after --")
            return 2
        plan = plan_schedule(a.job, a.at, cmd or ["true"], every_hours=a.every_hours, commit=a.commit)
        if a.action == "show":
            print(f"OS: {plan['os']}\nscript: {plan['script']}\n---\n{plan['body']}---")
            for k in ("register", "cron_line", "plist"):
                if k in plan:
                    print(f"{k}: {plan[k]}")
            return 0
        print(install_schedule(plan) if a.action == "install" else remove_schedule(plan))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
