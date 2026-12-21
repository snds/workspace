#!/usr/bin/env python3
"""upkeep.py — the workspace's nightly upkeep, with no agent and no session.

Sean, 2026-11-22: folding session notes, rerunning the harness and keeping batons fresh "should be
automated and completed irrespective of sessions". This is the stopgap he chose ("Timer now,
Synapse later"): a launchd timer runs it once a night on each Mac. It retires once Synapse's
scheduler (sy-service `schedule`, D80) runs the same steps from the tool manifests; see
02-shared-references/nightly-maintenance-recipe.md → "The upkeep timer".

It runs no model. It never edits content that needs judgment. In order:

  1. Preflight. The checkout must be on its recipe branch (main), with no merge or rebase under
     way, and no uncommitted edits to 09-tools/ (the timer then runs the checkout's own tools, so
     it only runs committed code).
  2. Fold and rebuild. `nightly.py --phases fold,rebuild,commit`: session fragments go into the
     log, generated files are rebuilt, and only the paths that run wrote are committed.
  3. Verify. `workspace-harness.py`. A failure is reported, not fixed.
  4. Drift checks. Every `09-tools/*.tool.json` run named "drift" whose safety is read-only.
     A tool registers by adding that run to its manifest; this file needs no change.
  5. Stale batons. A project baton (07-projects/*/SESSION-STATE.md) unchanged for --stale-days
     (default 21) whose README status isn't paused, done or archived. Refreshing one needs an
     agent, so the card asks the next agent in that project to do it
     ([[decision-no-unattended-runner]] stands: nothing here starts an agent).
  6. Test items. `test_items.py sweep`: every tracker in 02-shared-references/test-item-trackers.json
     whose token is set gets marked test items logged, closed-out ones recorded, and due ones
     retired with a reversible action; the ledger change is committed by itself. Tracker
     problems and items left to clear by hand become card lines (test-items-practice.md).
  7. Skill lifecycle. `skill-lifecycle.py usage` folds this device's route log into
     06-context/skill-usage/<device>.json, `index` recomputes shelved/active states, and only
     those two are committed. Waiting proposals, edits that want a label, and the review list
     become card lines (02-shared-references/skill-lifecycle.md).
  8. Push. Only a fast-forward of origin/main. Behind, diverged, or a refused push → a notice;
     a person or an agent session settles it.

Problems become session-start card lines through ~/.config/snds-workspace/telemetry/upkeep.json,
which session-status.py reads. Each run replaces that file, so a fixed problem clears itself.

  upkeep.py run [--root PATH] [--no-push] [--stale-days N] [--json]
  upkeep.py --self-test

Stdlib only; Python 3.9+. Exit 0 clean, 1 something needs a look, 2 could not run.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional

ROOT = Path(__file__).resolve().parents[1]
RECIPES = ROOT / "02-shared-references" / "review-recipes.json"
RECIPE = "snds/workspace"
STALE_DAYS = 21
QUIET_STATUSES = {"paused", "done", "archived", "complete", "completed", "retired"}
NIGHTLY_BUDGET_S = 240
HARNESS_TIMEOUT_S = 300
DRIFT_TIMEOUT_S = 120
GIT_TIMEOUT_S = 60
MAX_NOTICES = 5


def telemetry_file(home: Path) -> Path:
    return home / ".config" / "snds-workspace" / "telemetry" / "upkeep.json"


# ------------------------------------------------------------------ helpers

def git(cwd: Path, *args: str, timeout: float = GIT_TIMEOUT_S) -> tuple:
    try:
        p = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as e:
        return 2, f"{type(e).__name__}"
    return p.returncode, (p.stdout if p.returncode == 0 else p.stderr).strip()


def run_py(root: Path, script: str, args: List[str], timeout: float) -> tuple:
    """(exit code, stdout, stderr) of a checkout tool, run from the checkout's root."""
    path = root / "09-tools" / script
    if not path.is_file():
        return 2, "", f"{script} not found"
    try:
        p = subprocess.run([sys.executable, str(path), *args], cwd=str(root), capture_output=True,
                           text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 3, "", f"{script} timed out after {int(timeout)} s"
    except OSError as e:
        return 2, "", f"{script}: {type(e).__name__}"
    return p.returncode, p.stdout, p.stderr


def first_line(text: str, n: int = 140) -> str:
    for line in (text or "").splitlines():
        line = line.strip()
        if line:
            return line[:n]
    return ""


def resolve_root(given: Optional[str], home: Path) -> tuple:
    """(checkout, branch). --root wins; else the workspace recipe's checkout under home."""
    branch = "main"
    checkout = None
    try:
        repos = json.loads(RECIPES.read_text(encoding="utf-8")).get("repos") or {}
        r = repos.get(RECIPE) or {}
        branch = r.get("branch") or branch
        if r.get("checkout"):
            checkout = home / r["checkout"]
    except (OSError, ValueError, AttributeError):
        pass
    if given:
        checkout = Path(given).expanduser()
    return checkout, branch


# ------------------------------------------------------------------ steps

def preflight(root: Path, branch: str) -> Optional[str]:
    """A reason to stop before writing anything, or None."""
    if root is None or not (root / "AGENTS.md").is_file():
        return f"no workspace checkout at {root}"
    rc, cur = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0:
        return "not a git checkout"
    if cur != branch:
        return f"checkout is on {cur}, not {branch}"
    rc, gd = git(root, "rev-parse", "--git-dir")
    gdir = (root / gd) if rc == 0 else root / ".git"
    for marker in ("MERGE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD"):
        if (gdir / marker).exists():
            return "a merge or rebase is under way"
    rc, dirty = git(root, "status", "--porcelain", "--untracked-files=no", "--", "09-tools")
    if rc == 0 and dirty.strip():
        return "09-tools has uncommitted edits, so the timer won't run them"
    return None


def fold_rebuild(root: Path) -> dict:
    rc, out, err = run_py(root, "nightly.py", ["--phases", "fold,rebuild,commit", "--json",
                                               "--budget", str(NIGHTLY_BUDGET_S)], NIGHTLY_BUDGET_S + 30)
    rep = {"step": "fold-rebuild", "exit": rc, "status": None, "commit": None}
    try:
        data = json.loads(out)
        rep["status"], rep["commit"] = data.get("status"), data.get("commit")
    except ValueError:
        rep["commit"] = first_line(err) or first_line(out)
    rep["ok"] = rc == 0
    return rep


def verify(root: Path) -> dict:
    rc, out, err = run_py(root, "workspace-harness.py", [], HARNESS_TIMEOUT_S)
    tail = [ln for ln in (out + "\n" + err).splitlines() if ln.strip()]
    return {"step": "harness", "exit": rc, "ok": rc == 0, "summary": tail[-1][:160] if tail else ""}


def drift_checks(root: Path) -> List[dict]:
    out = []
    for man in sorted((root / "09-tools").glob("*.tool.json")):
        try:
            m = json.loads(man.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        run = ((m.get("run") or {}).get("drift")) if isinstance(m.get("run"), dict) else None
        if not isinstance(run, dict) or run.get("safety") != "read-only" or not m.get("entry"):
            continue
        args = [str(a) for a in run.get("args") or []]
        rc, o, e = run_py(root, str(m["entry"]), args, float(run.get("timeout_s") or DRIFT_TIMEOUT_S))
        out.append({"step": "drift", "tool": m.get("name") or man.stem, "exit": rc, "ok": rc == 0,
                    "summary": first_line(o) or first_line(e)})
    return out


def readme_status(project: Path) -> str:
    try:
        head = (project / "README.md").read_text(encoding="utf-8")[:2000]
    except OSError:
        return ""
    m = re.search(r"^status:\s*([A-Za-z-]+)", head, re.MULTILINE)
    return m.group(1).lower() if m else ""


def stale_batons(root: Path, days: int, now: Optional[float] = None) -> List[str]:
    """Projects whose baton hasn't changed in `days`: newest of its last commit and, when it has
    uncommitted edits, its file time."""
    now = time.time() if now is None else now
    limit = days * 86400
    out = []
    for baton in sorted((root / "07-projects").glob("*/SESSION-STATE.md")):
        project = baton.parent
        if readme_status(project) in QUIET_STATUSES:
            continue
        rel = str(baton.relative_to(root))
        rc, ct = git(root, "log", "-1", "--format=%ct", "--", rel)
        newest = int(ct) if rc == 0 and ct.strip().isdigit() else 0
        rc, st = git(root, "status", "--porcelain", "--", rel)
        if rc == 0 and st.strip():
            newest = max(newest, int(baton.stat().st_mtime))
        if newest and now - newest > limit:
            out.append(project.name)
    return out


LEDGER_REL = "06-context/test-items.jsonl"
RUNS_REL = "06-context/job-runs.jsonl"


def test_items_step(root: Path) -> Optional[dict]:
    """Sweep the trackers, then commit the ledger alone. None when the checkout has no sweep."""
    if not (root / "09-tools" / "test_items.py").is_file():
        return None
    # setup --auto first (installs the MCP CLI, schedules, records pending sign-ins), then the sweep.
    if (root / "09-tools" / "test_item_setup.py").is_file():
        rc, out, err = run_py(root, "test_item_setup.py", ["nightly", "--json"], DRIFT_TIMEOUT_S * 4)
    else:
        rc, out, err = run_py(root, "test_items.py", ["sweep", "--json"], DRIFT_TIMEOUT_S * 2)
    try:
        data = json.loads(out)
    except ValueError:
        return {"step": "test-items", "exit": rc, "ok": False, "notices": [],
                "summary": first_line(err) or first_line(out) or f"exit {rc}"}
    rep = {"step": "test-items", "exit": rc, "ok": True, "notices": list(data.get("notices") or []),
           "committed": False}
    paths = [p for p in (LEDGER_REL, RUNS_REL) if (root / p).exists()]
    rc_s, st = git(root, "status", "--porcelain", "--", *paths) if paths else (1, "")
    if rc_s == 0 and st.strip():
        git(root, "add", "--", *paths)
        rc_c, _ = git(root, "commit", "-q", "-m", "Test items: nightly sweep", "--", *paths)
        rep["committed"] = rc_c == 0
    return rep


LIFECYCLE_PATHS = ("06-context/skill-usage", "06-context/skill-lifecycle-index.json")


def lifecycle_step(root: Path) -> Optional[dict]:
    """Fold this device's route log into its usage file, recompute skill states, commit those two
    alone, and pass on the card lines (02-shared-references/skill-lifecycle.md). None when the
    checkout has no skill-lifecycle.py."""
    if not (root / "09-tools" / "skill-lifecycle.py").is_file():
        return None
    rep = {"step": "skill-lifecycle", "ok": True, "notices": [], "committed": False, "summary": ""}
    rc_u, out_u, err_u = run_py(root, "skill-lifecycle.py", ["usage"], DRIFT_TIMEOUT_S)
    rc_i, out_i, err_i = run_py(root, "skill-lifecycle.py", ["index"], DRIFT_TIMEOUT_S * 2)
    if rc_u != 0 or rc_i not in (0, 2):
        rep.update(ok=False, exit=rc_u or rc_i, summary=first_line(err_u or err_i) or first_line(out_u or out_i))
    elif rc_i == 2:
        rep["summary"] = first_line(err_i)  # refused (shallow clone, or no use data): no states written
    rc_n, out_n, _ = run_py(root, "skill-lifecycle.py", ["notices", "--json"], DRIFT_TIMEOUT_S * 2)
    try:
        rep["notices"] = list(json.loads(out_n).get("notices") or []) if rc_n == 0 else []
    except ValueError:
        pass
    paths = [p for p in LIFECYCLE_PATHS if (root / p).exists()]
    rc_s, st = git(root, "status", "--porcelain", "--", *paths) if paths else (1, "")
    if rc_s == 0 and st.strip():
        git(root, "add", "--", *paths)
        rc_c, _ = git(root, "commit", "-q", "-m", "Skill lifecycle: nightly usage and states", "--", *paths)
        rep["committed"] = rc_c == 0
    return rep


def push(root: Path, branch: str) -> dict:
    rep = {"step": "push", "ok": True, "note": ""}
    rc, err = git(root, "fetch", "--quiet", "origin", branch)
    if rc != 0:
        return {**rep, "ok": False, "note": f"fetch failed: {first_line(err)}"}
    remote = f"origin/{branch}"
    rc, counts = git(root, "rev-list", "--left-right", "--count", f"{remote}...HEAD")
    if rc != 0:
        return {**rep, "ok": False, "note": "could not compare with origin"}
    behind, ahead = (int(x) for x in counts.split())
    if ahead == 0:
        return {**rep, "note": "nothing to push" + (f"; {behind} new on origin" if behind else "")}
    if behind:
        return {**rep, "ok": False, "note": f"{ahead} local and {behind} remote commits; pull, then push by hand"}
    rc, err = git(root, "push", "origin", f"HEAD:{branch}", timeout=120)
    if rc != 0:
        return {**rep, "ok": False, "note": f"push refused: {first_line(err)}"}
    return {**rep, "note": f"pushed {ahead} commit(s)"}


# ------------------------------------------------------------------ the run

def notices_for(steps: List[dict], stale: List[str], days: int) -> List[str]:
    out = []
    for s in steps:
        if s.get("ok"):
            continue
        if s["step"] == "preflight":
            out.append(f"Nightly upkeep skipped: {s['note']}.")
        elif s["step"] == "fold-rebuild":
            out.append(f"Nightly fold and rebuild didn't finish ({s.get('status') or 'exit ' + str(s['exit'])}): "
                       f"{s.get('commit') or 'see nightly.py --dry-run'}.")
        elif s["step"] == "harness":
            out.append("Nightly harness run failed" + (f": {s['summary']}" if s.get("summary") else "") +
                       ". Run python3 09-tools/workspace-harness.py to see the gates.")
        elif s["step"] == "drift":
            out.append(f"Drift check {s['tool']} failed" + (f": {s['summary']}" if s.get("summary") else "") + ".")
        elif s["step"] == "push":
            out.append(f"Nightly upkeep didn't push: {s['note']}.")
        elif s["step"] == "test-items":
            out.append(f"Test-item sweep didn't run: {s.get('summary') or 'see test_items.py sweep'}.")
        elif s["step"] == "skill-lifecycle":
            out.append(f"Skill lifecycle step failed: {s.get('summary') or 'see skill-lifecycle.py index'}.")
    for s in steps:
        if s["step"] in ("test-items", "skill-lifecycle"):
            out.extend(s.get("notices") or [])
    if stale:
        names = ", ".join(stale[:6]) + (f" and {len(stale) - 6} more" if len(stale) > 6 else "")
        out.append(f"{len(stale)} baton(s) unchanged for {days}+ days: {names}. "
                   "Refresh the Live handoff at the next session in each project.")
    return out


def run(root: Optional[Path], branch: str, *, home: Path, do_push: bool = True, days: int = STALE_DAYS,
        now: Optional[float] = None) -> dict:
    steps: List[dict] = []
    stale: List[str] = []
    stop = preflight(root, branch)
    if stop:
        steps.append({"step": "preflight", "ok": False, "note": stop})
    else:
        steps.append(fold_rebuild(root))
        steps.append(verify(root))
        steps.extend(drift_checks(root))
        stale = stale_batons(root, days, now)
        ti = test_items_step(root)
        if ti:
            steps.append(ti)
        lc = lifecycle_step(root)
        if lc:
            steps.append(lc)
        if do_push:
            steps.append(push(root, branch))
    rep = {"ts": int(time.time() if now is None else now), "root": str(root), "steps": steps,
           "stale_batons": stale}
    rep["notices"] = [{"text": t} for t in notices_for(steps, stale, days)][:MAX_NOTICES]
    rep["ok"] = not rep["notices"]
    write_telemetry(home, rep)
    return rep


def write_telemetry(home: Path, rep: dict) -> None:
    path = telemetry_file(home)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(rep, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        pass


# ------------------------------------------------------------------ self-test

def self_test() -> int:
    import shutil
    import tempfile
    fails = 0

    def ok(name, cond, detail=""):
        nonlocal fails
        print(f"  {'ok  ' if cond else 'FAIL'} {name}" + (f" — {detail}" if detail and not cond else ""))
        fails += 0 if cond else 1

    tmp = Path(tempfile.mkdtemp(prefix="upkeep-test-"))
    env_keep = {k: os.environ.get(k) for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL",
                                               "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL")}
    os.environ.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"})
    try:
        home = tmp / "home"
        home.mkdir()
        remote = tmp / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
        root = tmp / "ws"
        subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
        tools = root / "09-tools"
        tools.mkdir()
        (root / "AGENTS.md").write_text("# contract\n")
        # A fake nightly: appends a line to the log, commits it, reports JSON like the real one.
        (tools / "nightly.py").write_text(
            "import json, subprocess, pathlib\n"
            "p = pathlib.Path('06-context/session-log.md'); p.parent.mkdir(exist_ok=True)\n"
            "p.write_text(p.read_text() + 'folded\\n' if p.exists() else 'folded\\n')\n"
            "subprocess.run(['git', 'add', str(p)]); subprocess.run(['git', 'commit', '-qm', 'nightly'])\n"
            "print(json.dumps({'status': 'ok', 'commit': 'committed 1 path(s)'}))\n")
        harness_rc = tools / "harness.rc"
        harness_rc.write_text("0")
        (tools / "workspace-harness.py").write_text(
            "import pathlib, sys\nrc = int((pathlib.Path(__file__).parent / 'harness.rc').read_text())\n"
            "print('verdict: ' + ('PASS' if rc == 0 else 'FAIL — 6 quality gates')); sys.exit(rc)\n")
        (tools / "probe.py").write_text("import sys\nprint('drift: pin moved'); sys.exit(1)\n")
        # A fake sweep: writes a ledger line and reports one card line, like the real one.
        (tools / "test_items.py").write_text(
            "import json, pathlib\n"
            "p = pathlib.Path('06-context/test-items.jsonl'); p.parent.mkdir(exist_ok=True)\n"
            "p.write_text((p.read_text() if p.exists() else '') + '{}\\n')\n"
            "print(json.dumps({'notices': ['Test items in fake: retired 1.']}))\n")
        # A fake lifecycle engine: writes a usage file and reports one card line, like the real one.
        (tools / "skill-lifecycle.py").write_text(
            "import json, pathlib, sys\n"
            "if sys.argv[1] == 'usage':\n"
            "    p = pathlib.Path('06-context/skill-usage/dev.json'); p.parent.mkdir(parents=True, exist_ok=True)\n"
            "    p.write_text('{}')\n"
            "elif sys.argv[1] == 'notices':\n"
            "    print(json.dumps({'notices': ['1 skill proposal(s) wait for your call.']}))\n")
        (tools / "probe.tool.json").write_text(json.dumps(
            {"name": "probe", "entry": "probe.py", "run": {"drift": {"args": [], "safety": "read-only"}}}))
        (tools / "writer.tool.json").write_text(json.dumps(
            {"name": "writer", "entry": "probe.py", "run": {"drift": {"args": [], "safety": "writes-workspace"}}}))
        for name, status in (("01-old", "active"), ("02-paused", "paused"), ("03-fresh", "active")):
            p = root / "07-projects" / name
            p.mkdir(parents=True)
            (p / "README.md").write_text(f"---\nstatus: {status}\n---\n")
            (p / "SESSION-STATE.md").write_text("baton\n")
        (root / ".gitignore").write_text("09-tools/harness.rc\n")
        g = lambda *a, **k: subprocess.run(["git", "-C", str(root), *a], check=True, capture_output=True, **k)
        old = "2026-01-01T00:00:00"
        g("add", "-A")
        g("commit", "-qm", "seed", env={**os.environ, "GIT_AUTHOR_DATE": old, "GIT_COMMITTER_DATE": old})
        (root / "07-projects" / "03-fresh" / "SESSION-STATE.md").write_text("baton, fresh\n")
        g("commit", "-qam", "fresh baton")
        g("remote", "add", "origin", str(remote))
        g("push", "-q", "origin", "main")

        rep = run(root, "main", home=home)
        steps = {s["step"]: s for s in rep["steps"]}
        ok("clean run folds and commits", steps["fold-rebuild"]["ok"], str(steps["fold-rebuild"]))
        ok("clean run pushes a fast-forward", steps["push"]["note"].startswith("pushed"), steps["push"]["note"])
        rc, rhead = git(remote, "rev-parse", "main")
        rc2, lhead = git(root, "rev-parse", "HEAD")
        ok("origin matches local after push", rhead == lhead)
        ok("read-only drift run is run", any(s["step"] == "drift" and s["tool"] == "probe" for s in rep["steps"]))
        ok("writing drift run is skipped", not any(s.get("tool") == "writer" for s in rep["steps"]))
        ok("stale baton found, paused and fresh skipped", rep["stale_batons"] == ["01-old"], str(rep["stale_batons"]))
        tf = telemetry_file(home)
        card = json.loads(tf.read_text())["notices"]
        ok("the sweep's ledger change is committed by itself",
           any(s["step"] == "test-items" and s.get("committed") for s in rep["steps"]), str(rep["steps"]))
        ok("the lifecycle usage file is committed by itself",
           any(s["step"] == "skill-lifecycle" and s.get("committed") for s in rep["steps"]), str(rep["steps"]))
        ok("the lifecycle card line is passed on", any("skill proposal" in n["text"] for n in rep["notices"]))
        ok("the sweep's card line is passed on", any("Test items in fake" in n["text"] for n in rep["notices"]))
        ok("notices name the drift and the stale baton",
           any("probe" in n["text"] for n in card) and any("01-old" in n["text"] for n in card), str(card))

        harness_rc.write_text("1")
        rep = run(root, "main", home=home)
        ok("a failing harness becomes a card line",
           any("harness run failed" in n["text"] and "6 quality gates" in n["text"] for n in rep["notices"]),
           str(rep["notices"]))
        harness_rc.write_text("0")

        # Diverged: someone pushed elsewhere; the timer must not pull or force.
        other = tmp / "other"
        subprocess.run(["git", "clone", "-q", str(remote), str(other)], check=True)
        (other / "x.md").write_text("elsewhere\n")
        subprocess.run(["git", "-C", str(other), "add", "x.md"], check=True)
        subprocess.run(["git", "-C", str(other), "commit", "-qm", "elsewhere"], check=True)
        subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"], check=True)
        rep = run(root, "main", home=home)
        push_step = [s for s in rep["steps"] if s["step"] == "push"][0]
        ok("diverged history is not pushed", not push_step["ok"] and "by hand" in push_step["note"], push_step["note"])
        rc, rhead2 = git(remote, "rev-parse", "main")
        ok("origin left as the other machine pushed it", rc == 0 and rhead2 != git(root, "rev-parse", "HEAD")[1])

        (tools / "nightly.py").write_text((tools / "nightly.py").read_text() + "# edited\n")
        rep = run(root, "main", home=home)
        ok("uncommitted tool edits stop the run", rep["steps"][0]["step"] == "preflight" and
           "09-tools" in rep["steps"][0]["note"], str(rep["steps"][0]))
        g("checkout", "-q", "--", "09-tools/nightly.py")

        g("checkout", "-q", "-b", "feature")
        rep = run(root, "main", home=home)
        ok("a feature branch stops the run", "not main" in rep["steps"][0].get("note", ""), str(rep["steps"][0]))
        g("checkout", "-q", "main")

        rep = run(tmp / "nowhere", "main", home=home)
        ok("a missing checkout stops the run", rep["steps"][0]["step"] == "preflight")
    finally:
        for k, v in env_keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"upkeep self-test: {'PASS' if not fails else f'{fails} FAIL'}")
    return 0 if not fails else 1


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Nightly workspace upkeep, no agent (see module doc).")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("run", help="run the upkeep once")
    r.add_argument("--root", help="the workspace checkout (default: the recipe's checkout under home)")
    r.add_argument("--no-push", action="store_true", help="commit locally, never push")
    r.add_argument("--stale-days", type=int, default=STALE_DAYS)
    r.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.cmd != "run":
        ap.print_help()
        return 2
    home = Path.home()
    root, branch = resolve_root(args.root, home)
    rep = run(root, branch, home=home, do_push=not args.no_push, days=args.stale_days)
    if args.json:
        print(json.dumps(rep, indent=2, sort_keys=True))
    else:
        for s in rep["steps"]:
            mark = "ok  " if s.get("ok") else "LOOK"
            print(f"{mark} {s['step']}" + (f" {s['tool']}" if s.get("tool") else "") +
                  f": {s.get('note') or s.get('commit') or s.get('summary') or ''}")
        for n in rep["notices"]:
            print(f"  card: {n['text']}")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
