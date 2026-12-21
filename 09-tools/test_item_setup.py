#!/usr/bin/env python3
"""test_item_setup.py — set up the test-item sweep on this device by itself, on any OS.

Sean, 2026-12-21: "Can this be mechanically scripted if it's not detected as running?" So a device
sets itself up. Nothing to remember, nothing to paste; the only person step is the click on a
tracker's own sign-in page, because a script must never sign in for you.

What `setup` makes true on this device, each step only when it's missing:

  1. The MCP CLI (MCPorter) is installed. With Node 24+ and npm: `npm install -g mcporter`.
     Otherwise through the OS's package manager: Homebrew on macOS (`brew install
     steipete/tap/mcporter`), winget on Windows (Node LTS first, then npm). Linux without Node 24
     is reported, not changed.
  2. Each MCP tracker is signed in. A cheap read with `--no-oauth` tells. When one isn't, it is
     marked pending in ~/.config/snds-workspace/jobs/sign-ins-pending.json. In an interactive run,
     the tracker's own browser sign-in opens (`mcporter auth <server>`); you click once.
  3. The sweep is scheduled here: a Mac with the upkeep timer already runs it; any other device
     gets `job_runs.py schedule install` (Task Scheduler, launchd or cron).

When it runs, with no one starting it:

  - **Every session start** (`session-status.py`, on every surface): if anything above is missing on
    this device, it starts `setup --interactive` in the background, at most once every 12 hours.
    So a new device, or a lapsed sign-in, gets a browser tab with the sign-in page; the card line
    says so. It never runs in CI, in a cloud container, or with WS_NO_AUTO_SETUP=1.
  - **Every night** (`upkeep.py` and the scheduled job): `setup --auto` first. It installs and
    schedules, records pending sign-ins, and never opens a browser.

  test_item_setup.py setup [--auto | --interactive] [--dry-run] [--json]
  test_item_setup.py nightly              setup --auto, then the sweep (what schedulers run)
  test_item_setup.py status               what's missing here, changing nothing
  test_item_setup.py --self-test

Stdlib only; Python 3.9+; macOS, Windows and Linux.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = Path.home() / ".config" / "snds-workspace" / "jobs"
PENDING = STATE_DIR / "sign-ins-pending.json"
LAST_AUTO = STATE_DIR / "setup-last-start.txt"
UPKEEP_PLIST = Path.home() / "Library" / "LaunchAgents" / "design.snds.workspace-upkeep.plist"
JOB = "test-items-sweep"
NUDGE_HOURS = 12
MIN_NODE = 24

Run = Callable[[List[str]], "subprocess.CompletedProcess[str]"]


def _run(cmd: List[str], timeout: int = 600) -> "subprocess.CompletedProcess[str]":
    exe = shutil.which(cmd[0]) or cmd[0]  # finds npm.cmd / winget.exe on Windows
    try:
        return subprocess.run([exe, *cmd[1:]], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as e:
        return subprocess.CompletedProcess(cmd, 127, "", type(e).__name__)


def _os() -> str:
    s = platform.system().lower()
    return "windows" if s.startswith("win") else "macos" if s == "darwin" else "linux"


def _node_major(run: Run) -> int:
    p = run(["node", "--version"])
    m = re.match(r"v?(\d+)", (p.stdout or "").strip()) if p.returncode == 0 else None
    return int(m.group(1)) if m else 0


# --- 1. the MCP CLI -------------------------------------------------------------------------

def ensure_cli(*, run: Run = _run, which: Callable[[str], Optional[str]] = shutil.which,
               os_name: Optional[str] = None, dry_run: bool = False) -> dict:
    """Make `mcporter` available. Returns {ok, did, note}."""
    if which("mcporter"):
        return {"ok": True, "did": "", "note": "mcporter is installed"}
    os_name = os_name or _os()
    steps: List[List[str]] = []
    if _node_major(run) >= MIN_NODE and which("npm"):
        steps = [["npm", "install", "-g", "mcporter"]]
    elif os_name == "macos" and which("brew"):
        steps = [["brew", "install", "steipete/tap/mcporter"]]
    elif os_name == "windows" and which("winget"):
        steps = [["winget", "install", "-e", "--id", "OpenJS.NodeJS", "--silent",
                  "--accept-source-agreements", "--accept-package-agreements"],
                 ["npm", "install", "-g", "mcporter"]]
    else:
        return {"ok": False, "did": "", "note": f"needs Node {MIN_NODE}+ (then: npm install -g mcporter)"}
    if dry_run:
        return {"ok": False, "did": " && ".join(" ".join(s) for s in steps), "note": "would install"}
    for s in steps:
        p = run(s)
        if p.returncode != 0:
            return {"ok": False, "did": " ".join(s), "note": f"{s[0]} failed: {(p.stderr or p.stdout).strip()[:120]}"}
    ok = bool(which("mcporter"))
    return {"ok": ok, "did": " && ".join(" ".join(s) for s in steps),
            "note": "installed" if ok else "installed, but not on PATH until a new shell"}


# --- 2. sign-ins ----------------------------------------------------------------------------

def mcp_servers(cfg: dict) -> Dict[str, str]:
    """{server URL: tracker name} for every enabled tracker that can sign in through MCP."""
    out: Dict[str, str] = {}
    for t in cfg.get("trackers") or []:
        if not t.get("enabled", True):
            continue
        base = {k: v for k, v in t.items() if k != "via"}
        for c in ([{**base, **v} for v in t["via"]] if t.get("via") else [base]):
            if c.get("adapter") == "mcp" and c.get("server"):
                out.setdefault(c["server"], t["name"])
    return out


def signed_in(server: str, cfg_entry: dict, *, probe: Optional[Callable[[dict], bool]] = None) -> Optional[bool]:
    """True signed in, False not, None couldn't tell (no CLI, network)."""
    if probe:
        return probe(cfg_entry)
    sys.path.insert(0, str(ROOT / "09-tools"))
    import test_item_trackers as tt
    try:
        tt.mcp_find(cfg_entry, dict(os.environ), "test-item")
        return True
    except tt.NoToken as e:
        return False if "not signed in" in str(e) else None
    except tt.TrackerError:
        return None


def _entry_for(cfg: dict, server: str) -> dict:
    for t in cfg.get("trackers") or []:
        base = {k: v for k, v in t.items() if k != "via"}
        for c in ([{**base, **v} for v in t["via"]] if t.get("via") else [base]):
            if c.get("server") == server:
                return c
    return {}


def _load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def open_sign_in(server: str, *, cli: str = "mcporter", log_dir: Path = STATE_DIR) -> str:
    """Start the tracker's own browser sign-in, detached, so nothing waits on the click."""
    log_dir.mkdir(parents=True, exist_ok=True)
    log = log_dir / f"sign-in-{re.sub(r'[^a-z0-9]+', '-', server.lower()).strip('-')[:40]}.log"
    exe = shutil.which(cli) or cli
    kw: dict = {"stdout": log.open("w", encoding="utf-8"), "stderr": subprocess.STDOUT, "stdin": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen([exe, "auth", server], **kw)  # noqa: S603 — fixed argv, our own CLI
    return str(log)


# --- 3. the schedule ------------------------------------------------------------------------

def schedule_present(os_name: Optional[str] = None, jobs_dir: Path = STATE_DIR) -> bool:
    os_name = os_name or _os()
    if os_name == "macos" and UPKEEP_PLIST.exists():
        return True  # upkeep runs the sweep every night
    return any((jobs_dir / f"{JOB}{ext}").exists() for ext in (".cmd", ".sh"))


def ensure_schedule(*, dry_run: bool = False, os_name: Optional[str] = None) -> dict:
    if schedule_present(os_name):
        return {"ok": True, "did": "", "note": "scheduled"}
    sys.path.insert(0, str(ROOT / "09-tools"))
    import job_runs as jr
    plan = jr.plan_schedule(JOB, "03:45", ["python", "09-tools/test_item_setup.py", "nightly"], every_hours=20,
                            commit=["06-context/test-items.jsonl"], os_name=os_name)
    if dry_run:
        return {"ok": False, "did": f"schedule {JOB} with {plan['os']}'s scheduler", "note": "would schedule"}
    msg = jr.install_schedule(plan)
    return {"ok": msg.startswith("installed"), "did": f"schedule {JOB}", "note": msg}


# --- the whole setup ------------------------------------------------------------------------

def setup(*, interactive: bool, dry_run: bool = False, root: Path = ROOT, cfg: Optional[dict] = None,
          run: Run = _run, which: Callable[[str], Optional[str]] = shutil.which,
          probe: Optional[Callable[[dict], bool]] = None, opener: Optional[Callable[[str], str]] = None,
          pending_path: Path = PENDING, os_name: Optional[str] = None, schedule: bool = True,
          device: Optional[str] = None) -> dict:
    sys.path.insert(0, str(root / "09-tools"))
    import job_runs as jr
    import test_item_trackers as tt
    cfg = cfg if cfg is not None else tt.load_config(root / "02-shared-references" / "test-item-trackers.json")
    device = device or jr.current_device(root)
    rep: dict = {"device": device, "steps": []}
    if jr.device_identity(device, root) in set(cfg.get("skip_device_identities") or []):
        rep["skipped"] = f"{device} is a work device; the personal sweep isn't set up there"
        return rep
    if device == "cloud":
        rep["skipped"] = "cloud container: nothing to set up"
        return rep
    servers = mcp_servers(cfg)
    if servers:
        rep["steps"].append({"step": "cli", **ensure_cli(run=run, which=which, os_name=os_name, dry_run=dry_run)})
    pending = _load(pending_path)
    for server, tracker in servers.items():
        state = signed_in(server, _entry_for(cfg, server), probe=probe) if which("mcporter") or probe else None
        step = {"step": "sign-in", "tracker": tracker, "server": server, "ok": state is True}
        if state is True:
            pending.pop(server, None)
            step["note"] = "signed in"
        elif state is False or state is None:
            rec = pending.setdefault(server, {"tracker": tracker, "since": int(time.time())})
            step["note"] = "not signed in" if state is False else "couldn't check (CLI or network)"
            if interactive and not dry_run and state is False:
                step["note"] += f"; opened the sign-in page (log: {(opener or open_sign_in)(server)})"
                rec["last_prompt"] = int(time.time())
        rep["steps"].append(step)
    if not dry_run:
        _save(pending_path, pending)
    if schedule:
        rep["steps"].append({"step": "schedule", **ensure_schedule(dry_run=dry_run, os_name=os_name)})
    rep["ok"] = all(s.get("ok") for s in rep["steps"])
    return rep


def missing_here(pending_path: Path = PENDING, os_name: Optional[str] = None) -> List[str]:
    """Cheap, no network: what this device still lacks."""
    out = []
    if not shutil.which("mcporter"):
        out.append("the MCP sign-in tool")
    for server, rec in _load(pending_path).items():
        out.append(f"{rec.get('tracker', server)} sign-in")
    if not schedule_present(os_name):
        out.append("the nightly schedule")
    return out


def session_start_nudge(*, env: Optional[dict] = None, now: Optional[float] = None,
                        last_path: Path = LAST_AUTO, spawn: Optional[Callable[[], None]] = None,
                        missing: Optional[Callable[[], List[str]]] = None, device: Optional[str] = None) -> Optional[str]:
    """Called by session-status at every session start. Starts setup in the background when this
    device lacks something, at most once per NUDGE_HOURS, and returns a card line. Never raises."""
    try:
        env = dict(os.environ) if env is None else env
        if env.get("CI") or env.get("GITHUB_ACTIONS") or env.get("WS_NO_AUTO_SETUP") == "1":
            return None
        if _os() == "linux" and not (env.get("DISPLAY") or env.get("WAYLAND_DISPLAY")):
            return None  # no screen for a sign-in page
        sys.path.insert(0, str(ROOT / "09-tools"))
        import job_runs as jr
        device = device or jr.current_device(ROOT)
        if device in ("cloud", "unknown") or jr.device_identity(device, ROOT) == "centric":
            return None
        lack = (missing or missing_here)()
        if not lack:
            return None
        now = time.time() if now is None else now
        try:
            last = float(last_path.read_text().strip())
        except (OSError, ValueError):
            last = float("-inf")
        if now - last < NUDGE_HOURS * 3600:
            return None
        last_path.parent.mkdir(parents=True, exist_ok=True)
        last_path.write_text(str(int(now)))
        (spawn or _spawn_setup)()
        return (f"Setting up the test-item sweep here ({', '.join(lack)}). A sign-in page may open in your "
                "browser; one click finishes it. python3 09-tools/test_item_setup.py status")
    except Exception:  # noqa: BLE001 — the card must never fail because of this
        return None


def _spawn_setup() -> None:
    kw: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL,
                "cwd": str(ROOT)}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200
    else:
        kw["start_new_session"] = True
    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "setup", "--interactive"], **kw)  # noqa: S603


# --- self-test ------------------------------------------------------------------------------

def self_test() -> int:
    fails: List[str] = []

    def expect(name: str, ok: bool) -> None:
        if not ok:
            fails.append(name)

    def fake_run(results: Dict[str, int], calls: List[List[str]], node: str = "v24.1.0") -> Run:
        def r(cmd: List[str]):
            calls.append(cmd)
            if cmd[:2] == ["node", "--version"]:
                return subprocess.CompletedProcess(cmd, 0 if node else 1, node, "")
            return subprocess.CompletedProcess(cmd, results.get(cmd[0], 0), "", "boom")
        return r

    installed: Dict[str, bool] = {}

    def which_factory(have: set):
        return lambda n: (n if n in have or installed.get(n) else None)

    calls: List[List[str]] = []
    have = {"npm"}
    r = ensure_cli(run=fake_run({}, calls), which=which_factory(have), os_name="linux")
    expect("node 24 + npm installs with npm", ["npm", "install", "-g", "mcporter"] in calls)
    calls.clear()
    ensure_cli(run=fake_run({}, calls, node="v20.0.0"), which=which_factory({"brew"}), os_name="macos")
    expect("old node on a Mac uses Homebrew", ["brew", "install", "steipete/tap/mcporter"] in calls)
    calls.clear()
    ensure_cli(run=fake_run({}, calls, node=""), which=which_factory({"winget"}), os_name="windows")
    expect("no node on Windows: winget Node, then npm", calls[1][0] == "winget" and calls[2][:3] == ["npm", "install", "-g"])
    calls.clear()
    r = ensure_cli(run=fake_run({}, calls, node=""), which=which_factory(set()), os_name="linux")
    expect("linux without node is reported, not changed", not r["ok"] and len(calls) == 1)
    r = ensure_cli(run=fake_run({}, calls), which=which_factory({"mcporter"}))
    expect("already installed does nothing", r["ok"] and not r["did"])
    calls.clear()
    r = ensure_cli(run=fake_run({}, calls), which=which_factory({"npm"}), dry_run=True, os_name="linux")
    expect("dry run installs nothing", not any(c[0] == "npm" for c in calls) and "npm install" in r["did"])

    cfg = {"trackers": [{"name": "linear", "enabled": True, "adapter": "mcp", "via": [
        {"adapter": "mcp", "server": "https://mcp.linear.app/mcp", "find_tool": "f", "retire_tool": "r"},
        {"adapter": "linear", "token_env": "X"}]},
        {"name": "off", "enabled": False, "adapter": "mcp", "server": "https://off.example/mcp"}]}
    expect("only enabled MCP sign-ins are listed", mcp_servers(cfg) == {"https://mcp.linear.app/mcp": "linear"})
    with tempfile.TemporaryDirectory() as td:
        pend = Path(td) / "pending.json"
        opened: List[str] = []
        common = dict(root=ROOT, cfg=cfg, run=fake_run({}, []), which=which_factory({"mcporter"}),
                      pending_path=pend, os_name="linux", schedule=False, device="personal-mbp")
        rep = setup(interactive=False, probe=lambda e: False, opener=lambda s: opened.append(s) or "log", **common)
        expect("auto setup marks a missing sign-in pending and opens nothing",
               "https://mcp.linear.app/mcp" in _load(pend) and not opened)
        rep = setup(interactive=True, probe=lambda e: False, opener=lambda s: opened.append(s) or "log", **common)
        expect("interactive setup opens the sign-in page once", opened == ["https://mcp.linear.app/mcp"]
               and "last_prompt" in _load(pend)["https://mcp.linear.app/mcp"])
        rep = setup(interactive=True, probe=lambda e: True, opener=lambda s: opened.append(s) or "log", **common)
        expect("a finished sign-in clears pending", _load(pend) == {} and rep["ok"])

        last = Path(td) / "last.txt"
        spawned: List[int] = []
        env = {"DISPLAY": ":0"}
        n1 = session_start_nudge(env=env, now=1000.0, last_path=last, spawn=lambda: spawned.append(1),
                                 missing=lambda: ["linear sign-in"], device="personal-mbp")
        n2 = session_start_nudge(env=env, now=2000.0, last_path=last, spawn=lambda: spawned.append(1),
                                 missing=lambda: ["linear sign-in"], device="personal-mbp")
        expect("a session start begins setup once, then waits 12 hours",
               bool(n1) and "linear sign-in" in n1 and n2 is None and spawned == [1])
        n3 = session_start_nudge(env={"CI": "true", "DISPLAY": ":0"}, now=99_999_999.0, last_path=last,
                                 spawn=lambda: spawned.append(1), missing=lambda: ["x"], device="personal-mbp")
        n4 = session_start_nudge(env=env, now=99_999_999.0, last_path=Path(td) / "l2", spawn=lambda: spawned.append(1),
                                 missing=lambda: ["x"], device="cloud")
        n5 = session_start_nudge(env=env, now=99_999_999.0, last_path=Path(td) / "l3", spawn=lambda: spawned.append(1),
                                 missing=lambda: [], device="personal-mbp")
        expect("never in CI, never in the cloud, silent when nothing is missing",
               n3 is None and n4 is None and n5 is None and spawned == [1])
    if fails:
        print("test_item_setup self-test: FAIL — " + "; ".join(fails))
        return 1
    print("test_item_setup self-test: ok")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("setup")
    mode = s.add_mutually_exclusive_group()
    mode.add_argument("--auto", action="store_true", help="never open a browser (timers)")
    mode.add_argument("--interactive", action="store_true", help="open sign-in pages that are needed")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--json", action="store_true")
    n = sub.add_parser("nightly")
    n.add_argument("--json", action="store_true")
    sub.add_parser("status")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.cmd == "setup":
        interactive = a.interactive or (not a.auto and sys.stdin.isatty())
        rep = setup(interactive=interactive, dry_run=a.dry_run)
        if a.json:
            print(json.dumps(rep, indent=2))
        else:
            if rep.get("skipped"):
                print(rep["skipped"])
            for st in rep["steps"]:
                print(f"{'✓' if st.get('ok') else '·'} {st['step']:<8} {st.get('tracker', '')} {st.get('note', '')}"
                      + (f" ({st['did']})" if st.get("did") else ""))
        return 0
    if a.cmd == "nightly":
        setup(interactive=False)
        p = subprocess.run([sys.executable, str(ROOT / "09-tools" / "test_items.py"), "sweep",
                            *(["--json"] if a.json else [])], cwd=str(ROOT))
        return p.returncode
    if a.cmd == "status":
        lack = missing_here()
        print("nothing missing on this device" if not lack else "missing here: " + ", ".join(lack))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
