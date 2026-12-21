#!/usr/bin/env python3
"""local-ci.py — run a repo's checks on whichever machine you are on, and tell GitHub the result.

Why it exists (Sean, 2026-12-21): GitHub Actions minutes kept running out, mostly on macOS and
Windows jobs (a macOS minute counts as 10, a Windows minute as 2, on private repos). Sean asked for
"SOMETHING that can run checks on whichever device I am on". He chose this tool over self-hosted
runners: it needs no Docker, no always-on machine, and no runner a stranger's pull request could
reach. Knowledge note: 08-knowledge/engineering/local-ci.md.

How it fits the one-harness rule (Sean, 2026-11-23): the repo carries only a thin manifest,
`.ws/checks.json` (which commands, on which systems). This tool, its trigger (the personal git
lane at pre-push, 09-tools/git_lanes.py) and the CI gate (.github/actions/local-ci-gate) all live
in the workspace.

  local-ci.py run    [--repo DIR] [--sha SHA] [--post] [--after-push] [--quiet] [--json]
  local-ci.py status [--repo DIR] [--sha SHA] [--json]
  local-ci.py covered --repo OWNER/NAME --sha SHA --os macos|windows|linux   (for CI)
  local-ci.py init   [--repo DIR] [--write]
  local-ci.py --self-test

`run` runs every check whose `os` list names this system, in the working tree when it is clean and
at SHA, otherwise in a throwaway `git worktree` at SHA (so the result always matches the commit).
A check may list `requires` (programs such as cargo or pwsh): on a machine without one, the
check is skipped and the run never posts success, so CI still covers that system. The sign-in is
whatever `gh` this machine already has (the workspace's gh shim picks the owner's account).
It adds a row to the shared run record (job_runs.py, job `local-ci`, no repo named), and
writes a receipt to ~/.config/snds-workspace/telemetry/local-ci/<owner>__<name>/<sha>.json.
With --post it sets a GitHub commit status `local-ci/<os>` on SHA, so the pull request shows it.
--after-push waits (up to 10 minutes) for SHA to reach GitHub before posting: the pre-push lane
starts the run before git has sent the commit.

`covered` is what CI asks: is there a green `local-ci/<os>` status on this commit? It prints
`covered=true|false` (and appends it to $GITHUB_OUTPUT when set). Exit 0 either way; 2 when it
could not ask. A workflow then skips its macOS or Windows job when the commit is covered.

Posting only ever goes to a repo whose owner context-remotes.json declares personal. An employer
repo gets no status and no receipt upload; `run` still works there as a plain local runner.

Exit codes: run 0 all passed · 1 a check failed · 2 could not run (no manifest, bad manifest, git
error). status/init 0 · 2. Stdlib only; Python 3.9+; macOS, Windows and Linux.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ".ws/checks.json"
CONTEXT_REMOTES = "02-shared-references/delivery-playbooks/context-remotes.json"
STATUS_PREFIX = "local-ci/"
OS_NAMES = ("macos", "windows", "linux")
DEFAULT_TIMEOUT_S = 1200
PUSH_WAIT_S = 600
PUSH_POLL_S = 10
GH_TIMEOUT_S = 30
TAG = "local-ci"


# --------------------------------------------------------------------------- small helpers


def this_os() -> str:
    s = platform.system().lower()
    if s == "darwin":
        return "macos"
    if s.startswith("win"):
        return "windows"
    return "linux"


def device_name() -> str:
    """The device id from devices.json (work-mbp, personal-mbp, enterprise-pc), through the same
    profile_resolve.current_device every lane uses; else the short hostname. Never an address."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("profile_resolve", Path(__file__).with_name("profile_resolve.py"))
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            dev = mod.current_device(root=ROOT)
            if dev.get("id") and dev.get("id") != "unknown":
                return str(dev["id"])
    except Exception:  # noqa: BLE001 - a label is cosmetic; fall back to the hostname
        pass
    try:
        return re.sub(r"[^A-Za-z0-9._-]", "", socket.gethostname().split(".")[0])[:40] or "this-device"
    except OSError:
        return "this-device"


def missing_tools(c: dict) -> List[str]:
    """The `requires` programs this machine lacks. A check that needs one is skipped, and a run with
    a skipped check never posts success: the commit stays uncovered, so CI runs that system's job."""
    return [t for t in c.get("requires") or [] if not shutil.which(t)]


def home_dir() -> Path:
    return Path(os.environ.get("WS_LOCAL_CI_HOME") or Path.home())


def _git(repo: Path, args: List[str], timeout: int = 60) -> Tuple[int, str]:
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        return 2, ""


def repo_top(start: Path) -> Optional[Path]:
    rc, out = _git(start, ["rev-parse", "--show-toplevel"])
    return Path(out) if rc == 0 and out else None


def origin_slug(repo: Path) -> Optional[Tuple[str, str]]:
    """(owner, name) from origin's URL, for github.com remotes only."""
    rc, url = _git(repo, ["remote", "get-url", "origin"])
    if rc != 0 or not url:
        return None
    m = re.search(r"github\.com[:/]+([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", url)
    if not m:
        m = re.search(r"^git@[^:]+:([^/\s]+)/([^/\s]+?)(?:\.git)?$", url)  # ssh aliases (github-work)
    return (m.group(1), m.group(2)) if m else None


def owner_class(owner: str, root: Path = ROOT) -> str:
    """personal | employer | unknown, from context-remotes.json. Unknown never posts."""
    try:
        data = json.loads((root / CONTEXT_REMOTES).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "unknown"
    for row in data.get("owners") or []:
        if row.get("host") == "github.com" and str(row.get("owner", "")).lower() == owner.lower():
            return str(row.get("class") or "unknown")
    return "unknown"


# --------------------------------------------------------------------------- manifest


def load_manifest(repo: Path) -> Tuple[Optional[dict], str]:
    p = repo / MANIFEST
    if not p.is_file():
        return None, f"no {MANIFEST} in {repo.name} (draft one with: local-ci.py init --repo {repo} --write)"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except ValueError as exc:
        return None, f"{MANIFEST} is not valid JSON ({exc})"
    problems = validate_manifest(data)
    if problems:
        return None, f"{MANIFEST}: " + "; ".join(problems)
    return data, ""


def validate_manifest(data: Any) -> List[str]:
    out: List[str] = []
    if not isinstance(data, dict):
        return ["the top level must be an object"]
    if data.get("version") != 1:
        out.append("version must be 1")
    checks = data.get("checks")
    if not isinstance(checks, list) or not checks:
        return out + ["checks must be a non-empty list"]
    seen = set()
    for i, c in enumerate(checks):
        where = f"checks[{i}]"
        if not isinstance(c, dict):
            out.append(f"{where} must be an object")
            continue
        cid = c.get("id")
        if not isinstance(cid, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,40}", cid or ""):
            out.append(f"{where}.id must be a short lowercase name")
        elif cid in seen:
            out.append(f"{where}.id {cid!r} is used twice")
        seen.add(cid)
        run = c.get("run")
        if not (isinstance(run, str) and run.strip()) and not (
                isinstance(run, list) and run and all(isinstance(a, str) for a in run)):
            out.append(f"{where}.run must be a command string or a list of arguments")
        oss = c.get("os", list(OS_NAMES))
        if not isinstance(oss, list) or not oss or any(o not in OS_NAMES for o in oss):
            out.append(f"{where}.os must list some of {', '.join(OS_NAMES)}")
        req = c.get("requires", [])
        if not isinstance(req, list) or any(not isinstance(x, str) or not x for x in req):
            out.append(f"{where}.requires must list program names")
        t = c.get("timeout_s", DEFAULT_TIMEOUT_S)
        if not isinstance(t, int) or t <= 0:
            out.append(f"{where}.timeout_s must be a positive whole number")
        cwd = c.get("cwd", ".")
        if not isinstance(cwd, str) or Path(cwd).is_absolute() or ".." in Path(cwd).parts:
            out.append(f"{where}.cwd must be a path inside the repo")
    return out


def checks_for(manifest: dict, os_name: str) -> List[dict]:
    return [c for c in manifest["checks"] if os_name in c.get("os", list(OS_NAMES))]


# --------------------------------------------------------------------------- running


def _run_check(c: dict, tree: Path, quiet: bool) -> dict:
    miss = missing_tools(c)
    if miss:
        if not quiet:
            print(f"{TAG}: - {c['id']} skipped (this machine lacks {', '.join(miss)})", flush=True)
        return {"id": c["id"], "state": "skip", "exit": None, "seconds": 0, "tail": [f"missing: {', '.join(miss)}"]}
    run = c["run"]
    cwd = tree / c.get("cwd", ".")
    t0 = time.time()
    if not quiet:
        print(f"{TAG}: ▶ {c['id']}", flush=True)
    try:
        r = subprocess.run(run, shell=isinstance(run, str), cwd=str(cwd), capture_output=True, text=True,
                           timeout=c.get("timeout_s", DEFAULT_TIMEOUT_S), errors="replace")
        code: Optional[int] = r.returncode
        tail = ((r.stdout or "") + (r.stderr or "")).splitlines()[-20:]
        state = "pass" if r.returncode == 0 else "fail"
    except subprocess.TimeoutExpired:
        code, tail, state = None, [f"stopped after {c.get('timeout_s', DEFAULT_TIMEOUT_S)} s"], "fail"
    except OSError as exc:
        code, tail, state = None, [f"could not start: {exc}"], "fail"
    secs = round(time.time() - t0, 1)
    if not quiet:
        print(f"{TAG}: {'✓' if state == 'pass' else '✗'} {c['id']} ({secs:g} s)", flush=True)
        if state == "fail":
            for ln in tail:
                print(f"    {ln}")
    return {"id": c["id"], "state": state, "exit": code, "seconds": secs, "tail": tail if state == "fail" else []}


def _tree_for(repo: Path, sha: str) -> Tuple[Path, Optional[Path], str]:
    """(tree to run in, worktree to remove afterwards, how). Clean and at SHA: run in place, so
    installed dependencies (node_modules, target/) are reused. Otherwise a detached worktree."""
    rc_head, head = _git(repo, ["rev-parse", "HEAD"])
    rc_st, st = _git(repo, ["status", "--porcelain", "--untracked-files=no"])
    if rc_head == 0 and head == sha and rc_st == 0 and not st:
        return repo, None, "in-place"
    tmp = Path(tempfile.mkdtemp(prefix="local-ci-"))
    wt = tmp / "tree"
    rc, _ = _git(repo, ["worktree", "add", "--detach", str(wt), sha], timeout=300)
    if rc != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        raise RuntimeError(f"could not check out {sha[:12]} in a worktree")
    return wt, wt, "worktree"


def _drop_worktree(repo: Path, wt: Optional[Path]) -> None:
    if wt is None:
        return
    _git(repo, ["worktree", "remove", "--force", str(wt)], timeout=120)
    shutil.rmtree(wt.parent, ignore_errors=True)


def receipt_dir(slug: Optional[Tuple[str, str]], repo: Path) -> Path:
    name = f"{slug[0]}__{slug[1]}" if slug else repo.name
    return home_dir() / ".config" / "snds-workspace" / "telemetry" / "local-ci" / name


def write_receipt(rec: dict, slug: Optional[Tuple[str, str]], repo: Path) -> Path:
    d = receipt_dir(slug, repo)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{rec['sha']}-{rec['os']}.json"
    body = json.dumps(rec, indent=2) + "\n"
    p.write_text(body, encoding="utf-8")
    (d / "last.json").write_text(body, encoding="utf-8")
    return p


def shared_record(rec: dict, via: str) -> None:
    """One row in the workspace's shared run record (09-tools/job_runs.py, 06-context/job-runs.jsonl),
    so the session card and other devices see which machine last ran local CI and how it went.
    The row names no repo: the workspace is public and some repos are not. every_hours 0 marks an
    event job (it runs per push), which is never overdue. Fail-open: a record error never fails a run."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("job_runs", Path(__file__).with_name("job_runs.py"))
        if not spec or not spec.loader:
            return
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        n = len(rec["checks"])
        passed = sum(1 for c in rec["checks"] if c["state"] == "pass")
        kw = {"path": Path(os.environ["WS_LOCAL_CI_RECORD"])} if os.environ.get("WS_LOCAL_CI_RECORD") else {}
        mod.record("local-ci", rec["state"] == "success", every_hours=0, via=via,
                   note=f"{rec['os']} {passed}/{n} {rec['state']}", device=rec["device"], **kw)
    except Exception:  # noqa: BLE001
        pass


# --------------------------------------------------------------------------- GitHub


def _gh(args: List[str], timeout: int = GH_TIMEOUT_S) -> Tuple[int, str]:
    gh = os.environ.get("WS_LOCAL_CI_GH") or shutil.which("gh")
    if not gh:
        return 127, "gh is not installed"
    try:
        r = subprocess.run([gh, *args], capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or "").strip() or (r.stderr or "").strip()
    except (OSError, subprocess.SubprocessError) as exc:
        return 2, str(exc)


def commit_on_github(slug: Tuple[str, str], sha: str) -> bool:
    rc, _ = _gh(["api", f"repos/{slug[0]}/{slug[1]}/commits/{sha}", "--jq", ".sha"])
    return rc == 0


def post_status(slug: Tuple[str, str], sha: str, os_name: str, state: str, description: str) -> Tuple[bool, str]:
    rc, out = _gh(["api", "-X", "POST", f"repos/{slug[0]}/{slug[1]}/statuses/{sha}",
                   "-f", f"state={state}", "-f", f"context={STATUS_PREFIX}{os_name}",
                   "-f", f"description={description[:139]}"])
    return rc == 0, out


def statuses(slug: Tuple[str, str], sha: str) -> Optional[List[dict]]:
    rc, out = _gh(["api", f"repos/{slug[0]}/{slug[1]}/commits/{sha}/statuses?per_page=100"])
    if rc != 0:
        return None
    try:
        rows = json.loads(out or "[]")
    except ValueError:
        return None
    return [r for r in rows if str(r.get("context", "")).startswith(STATUS_PREFIX)]


def latest_by_context(rows: List[dict]) -> Dict[str, dict]:
    """GitHub lists a commit's statuses newest first; the first row per context is current."""
    out: Dict[str, dict] = {}
    for r in rows:
        out.setdefault(str(r.get("context")), r)
    return out


# --------------------------------------------------------------------------- commands


def cmd_run(a: argparse.Namespace) -> int:
    repo = repo_top(Path(a.repo or os.getcwd()))
    if repo is None:
        print(f"{TAG}: not inside a git repository", file=sys.stderr)
        return 2
    manifest, why = load_manifest(repo)
    if manifest is None:
        print(f"{TAG}: {why}", file=sys.stderr)
        return 2
    rc, sha = _git(repo, ["rev-parse", a.sha or "HEAD"])
    if rc != 0 or not re.fullmatch(r"[0-9a-f]{40}", sha):
        print(f"{TAG}: cannot resolve {a.sha or 'HEAD'}", file=sys.stderr)
        return 2
    os_name = this_os()
    todo = checks_for(manifest, os_name)
    slug = origin_slug(repo)
    may_post = bool(a.post and slug and owner_class(slug[0]) == "personal")
    if a.post and not may_post and not a.quiet:
        print(f"{TAG}: not posting — only repos whose owner is declared personal get a status", file=sys.stderr)
    if not todo:
        if not a.quiet:
            print(f"{TAG}: no checks for {os_name} in {MANIFEST}; nothing to do")
        return 0
    pushed = True
    if may_post and a.after_push:
        deadline = time.time() + PUSH_WAIT_S
        pushed = commit_on_github(slug, sha)
        while not pushed and time.time() < deadline:
            time.sleep(PUSH_POLL_S)
            pushed = commit_on_github(slug, sha)
    if may_post and pushed:
        post_status(slug, sha, os_name, "pending", f"running {len(todo)} checks on {device_name()}")
    t0 = time.time()
    try:
        tree, wt, how = _tree_for(repo, sha)
    except RuntimeError as exc:
        print(f"{TAG}: {exc}", file=sys.stderr)
        if may_post and pushed:
            post_status(slug, sha, os_name, "error", str(exc))
        return 2
    try:
        results = [_run_check(c, tree, a.quiet) for c in todo]
    finally:
        _drop_worktree(repo, wt)
    failed = [r["id"] for r in results if r["state"] == "fail"]
    skipped = [r["id"] for r in results if r["state"] == "skip"]
    secs = round(time.time() - t0)
    # A skipped check is not a pass: the status stays pending-free and CI still runs this system.
    state = "failure" if failed else "skipped" if skipped else "success"
    passed = len(todo) - len(failed) - len(skipped)
    desc = (f"{passed}/{len(todo)} passed on {device_name()} in {secs} s"
            + (f"; failed: {', '.join(failed)}" if failed else "")
            + (f"; skipped (tools missing here): {', '.join(skipped)}" if skipped else ""))
    rec = {"schema": 1, "repo": f"{slug[0]}/{slug[1]}" if slug else repo.name, "sha": sha, "os": os_name,
           "device": device_name(), "tree": how, "state": state, "seconds": secs,
           "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "checks": results,
           "posted": False}
    if may_post:
        if not pushed:
            pushed = commit_on_github(slug, sha)
        if pushed:
            # GitHub has no "skipped" state; "error" keeps the commit uncovered and says why.
            ok, out = post_status(slug, sha, os_name, "error" if state == "skipped" else state, desc)
            rec["posted"] = ok
            if not ok and not a.quiet:
                print(f"{TAG}: could not post the status ({out[:200]})", file=sys.stderr)
    path = write_receipt(rec, slug, repo)
    shared_record(rec, via="pre-push" if a.after_push else "manual")
    if a.json:
        print(json.dumps(rec, indent=2))
    elif not a.quiet:
        print(f"{TAG}: {'✓' if state == 'success' else '✗' if failed else '–'} {desc}" + (" · posted to GitHub" if rec["posted"] else ""))
        print(f"{TAG}: receipt {path}")
    return 1 if failed else 0


def cmd_status(a: argparse.Namespace) -> int:
    repo = repo_top(Path(a.repo or os.getcwd()))
    if repo is None:
        print(f"{TAG}: not inside a git repository", file=sys.stderr)
        return 2
    rc, sha = _git(repo, ["rev-parse", a.sha or "HEAD"])
    if rc != 0:
        return 2
    slug = origin_slug(repo)
    local = []
    d = receipt_dir(slug, repo)
    for os_name in OS_NAMES:
        p = d / f"{sha}-{os_name}.json"
        if p.is_file():
            try:
                local.append(json.loads(p.read_text(encoding="utf-8")))
            except ValueError:
                pass
    remote = statuses(slug, sha) if slug else None
    cur = latest_by_context(remote or [])
    if a.json:
        print(json.dumps({"sha": sha, "local": local, "github": list(cur.values()) if remote is not None else None},
                         indent=2))
        return 0
    print(f"{TAG}: {sha[:12]}")
    for r in local:
        print(f"  this machine · {r['os']}: {r['state']} on {r['device']} ({r['seconds']} s)")
    if not local:
        print("  this machine: no run for this commit")
    if remote is None:
        print("  GitHub: could not read statuses (gh missing, offline, or not pushed)")
    else:
        for ctx, r in sorted(cur.items()):
            print(f"  GitHub · {ctx}: {r.get('state')} — {r.get('description')}")
        if not cur:
            print("  GitHub: no local-ci status on this commit")
    return 0


def cmd_covered(a: argparse.Namespace) -> int:
    if a.os not in OS_NAMES or not re.fullmatch(r"[^/\s]+/[^/\s]+", a.repo or ""):
        print(f"{TAG}: covered needs --repo OWNER/NAME and --os {'|'.join(OS_NAMES)}", file=sys.stderr)
        return 2
    owner, name = a.repo.split("/", 1)
    rows = statuses((owner, name), a.sha)
    if rows is None:
        print(f"{TAG}: could not read statuses for {a.sha[:12]}; treating as not covered", file=sys.stderr)
        covered = False
        rc = 2
    else:
        cur = latest_by_context(rows).get(f"{STATUS_PREFIX}{a.os}")
        covered = bool(cur and cur.get("state") == "success")
        rc = 0
    line = f"covered={'true' if covered else 'false'}"
    print(line)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    return rc


def draft_checks(repo: Path) -> List[dict]:
    """A starting manifest from the files the repo has. Sean or an agent edits it before committing."""
    out: List[dict] = []
    pkg = repo / "package.json"
    if pkg.is_file():
        try:
            scripts = (json.loads(pkg.read_text(encoding="utf-8")).get("scripts") or {})
        except ValueError:
            scripts = {}
        pm = "pnpm" if (repo / "pnpm-lock.yaml").is_file() else "yarn" if (repo / "yarn.lock").is_file() else "npm"
        for key in ("lint", "typecheck", "test", "build"):
            if key in scripts:
                out.append({"id": f"js-{key}", "run": f"{pm} run {key}", "os": list(OS_NAMES)})
    if (repo / "Cargo.toml").is_file():
        out += [{"id": "rust-fmt", "run": ["cargo", "fmt", "--all", "--check"], "os": list(OS_NAMES)},
                {"id": "rust-clippy", "run": ["cargo", "clippy", "--all-targets", "--", "-D", "warnings"],
                 "os": list(OS_NAMES)},
                {"id": "rust-test", "run": ["cargo", "test"], "os": list(OS_NAMES), "timeout_s": 1800}]
    if (repo / "pyproject.toml").is_file() or (repo / "pytest.ini").is_file():
        out.append({"id": "py-test", "run": ["python3", "-m", "pytest", "-q"], "os": list(OS_NAMES)})
    if (repo / "Package.swift").is_file():
        out.append({"id": "swift-test", "run": ["swift", "test"], "os": ["macos"], "timeout_s": 1800})
    return out


def cmd_init(a: argparse.Namespace) -> int:
    repo = repo_top(Path(a.repo or os.getcwd()))
    if repo is None:
        print(f"{TAG}: not inside a git repository", file=sys.stderr)
        return 2
    target = repo / MANIFEST
    if target.exists():
        print(f"{TAG}: {MANIFEST} already exists; edit it by hand")
        return 0
    checks = draft_checks(repo)
    if not checks:
        checks = [{"id": "replace-me", "run": "echo 'name this repo's checks here' && exit 1", "os": list(OS_NAMES)}]
    body = json.dumps({"version": 1,
                       "doc": "Checks the workspace's local-ci.py runs on whichever machine pushes. "
                              "See the workspace's 08-knowledge/engineering/local-ci.md.",
                       "checks": checks}, indent=2) + "\n"
    if not a.write:
        print(body, end="")
        print(f"{TAG}: draft only; add --write to save it as {MANIFEST}", file=sys.stderr)
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body, encoding="utf-8")
    print(f"{TAG}: wrote {target} — review the commands, then commit it")
    return 0


# --------------------------------------------------------------------------- self-test


def self_test() -> int:
    fails: List[str] = []

    def ok(cond: bool, what: str) -> None:
        if not cond:
            fails.append(what)

    ok(validate_manifest({"version": 1, "checks": [{"id": "a", "run": "true"}]}) == [], "a minimal manifest is valid")
    ok(validate_manifest({"version": 1, "checks": [{"id": "A B", "run": ""}]}) != [], "bad id and empty run refused")
    ok(validate_manifest({"version": 1, "checks": [{"id": "a", "run": "x", "cwd": "../up"}]}) != [], "cwd escape refused")
    ok(validate_manifest({"version": 1, "checks": [{"id": "a", "run": "x", "os": ["beos"]}]}) != [], "unknown os refused")
    ok(len(checks_for({"checks": [{"id": "a", "run": "x", "os": ["windows"]}, {"id": "b", "run": "y"}]}, "macos")) == 1,
       "os filter")
    ok(latest_by_context([{"context": "local-ci/macos", "state": "success"},
                          {"context": "local-ci/macos", "state": "failure"}])["local-ci/macos"]["state"] == "success",
       "the newest status per context wins")
    ok(owner_class("snds") == "personal", "snds is personal")
    # The employer owner is read from the table, never written here (the public-content scan).
    emp = next((r["owner"] for r in json.loads((ROOT / CONTEXT_REMOTES).read_text(encoding="utf-8")).get("owners", [])
                if r.get("host") == "github.com" and r.get("class") == "employer"), None)
    ok(emp is None or owner_class(emp) == "employer", "the employer owner is not personal")
    ok(owner_class("someone-else") == "unknown", "an unlisted owner is unknown")

    if shutil.which("git"):
        with tempfile.TemporaryDirectory() as td:
            t = Path(td)
            repo = t / "repo"
            repo.mkdir()
            env_keep = dict(os.environ)
            os.environ["WS_LOCAL_CI_HOME"] = str(t / "home")
            # A fake gh that records calls and says every commit exists.
            log = t / "gh.log"
            fake = t / ("gh.cmd" if this_os() == "windows" else "gh")
            if this_os() == "windows":
                fake.write_text(f"@echo %* >> \"{log}\"\r\n@echo []\r\n", encoding="utf-8")
            else:
                fake.write_text(f"#!/bin/sh\necho \"$@\" >> '{log}'\necho '[]'\n", encoding="utf-8")
                fake.chmod(0o755)
            os.environ["WS_LOCAL_CI_GH"] = str(fake)
            os.environ["WS_LOCAL_CI_RECORD"] = str(t / "job-runs.jsonl")
            try:
                g = ["git", "-C", str(repo)]
                subprocess.run([*g, "init", "-q"], check=True)
                subprocess.run([*g, "config", "user.email", "t@example.invalid"], check=True)
                subprocess.run([*g, "config", "user.name", "t"], check=True)
                subprocess.run([*g, "remote", "add", "origin", "https://github.com/snds/fixture.git"], check=True)
                py = sys.executable.replace("\\", "/")
                manifest = {"version": 1, "checks": [
                    {"id": "passes", "run": [py, "-c", "print('ok')"]},
                    {"id": "reads-file", "run": [py, "-c", "import sys; sys.exit(0 if open('f.txt').read()=='one' else 3)"]},
                ]}
                (repo / ".ws").mkdir()
                (repo / MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
                (repo / "f.txt").write_text("one", encoding="utf-8")
                subprocess.run([*g, "add", "-A"], check=True)
                subprocess.run([*g, "commit", "-q", "-m", "one"], check=True)
                sha1 = _git(repo, ["rev-parse", "HEAD"])[1]
                ns = argparse.Namespace(repo=str(repo), sha=None, post=True, after_push=False, quiet=True, json=False)
                ok(cmd_run(ns) == 0, "a clean tree passes in place")
                rec = json.loads((receipt_dir(("snds", "fixture"), repo) / f"{sha1}-{this_os()}.json").read_text())
                ok(rec["tree"] == "in-place" and rec["state"] == "success" and rec["posted"], "receipt: in place, posted")
                if Path(__file__).with_name("job_runs.py").is_file():
                    rows = [json.loads(x) for x in (t / "job-runs.jsonl").read_text(encoding="utf-8").splitlines()]
                    ok(rows and rows[-1]["job"] == "local-ci" and rows[-1]["ok"] and rows[-1]["every_hours"] == 0
                       and "fixture" not in json.dumps(rows), "the shared record gets a row that names no repo")
                calls = log.read_text(encoding="utf-8") if log.exists() else ""
                ok(f"context={STATUS_PREFIX}{this_os()}" in calls and "state=success" in calls, "a success status is posted")
                # A dirty tree runs SHA in a worktree, not the edited file.
                (repo / "f.txt").write_text("edited", encoding="utf-8")
                ok(cmd_run(ns) == 0, "a dirty tree is tested at the commit, in a worktree")
                rec = json.loads((receipt_dir(("snds", "fixture"), repo) / "last.json").read_text())
                ok(rec["tree"] == "worktree", "receipt says worktree")
                ok(_git(repo, ["worktree", "list"])[1].count("\n") == 0, "the worktree is removed afterwards")
                # A failing check fails the run and posts failure.
                subprocess.run([*g, "commit", "-q", "-am", "two"], check=True)
                log.write_text("", encoding="utf-8")
                ok(cmd_run(ns) == 1, "a failing check exits 1")
                ok("state=failure" in log.read_text(encoding="utf-8"), "a failure status is posted")
                # A check whose program is missing here is skipped, and the commit stays uncovered.
                m2 = dict(manifest, checks=[{"id": "needs-tool", "run": "x", "requires": ["no-such-tool-xyz"]}])
                (repo / MANIFEST).write_text(json.dumps(m2), encoding="utf-8")
                subprocess.run([*g, "commit", "-q", "-am", "three"], check=True)
                log.write_text("", encoding="utf-8")
                ok(cmd_run(ns) == 0, "a skipped check is not a failure")
                calls = log.read_text(encoding="utf-8")
                ok("state=error" in calls and "state=success" not in calls, "a skipped check never posts success")
                # An employer remote never posts.
                subprocess.run([*g, "remote", "set-url", "origin", f"https://github.com/{emp or 'unlisted-owner'}/x.git"],
                               check=True)
                log.write_text("", encoding="utf-8")
                cmd_run(ns)
                ok("statuses" not in log.read_text(encoding="utf-8"), "an employer repo gets no status")
                # init drafts from package.json without writing.
                (repo / "package.json").write_text(json.dumps({"scripts": {"test": "x", "lint": "y"}}), encoding="utf-8")
                ok([c["id"] for c in draft_checks(repo)] == ["js-lint", "js-test"], "init drafts js checks")
            finally:
                os.environ.clear()
                os.environ.update(env_keep)
    else:
        print(f"{TAG}: self-test: git not found; repo cases skipped")

    for f in fails:
        print(f"{TAG}: self-test FAIL: {f}")
    print(f"{TAG}: self-test {'ok' if not fails else 'FAILED'} ({len(fails)} failures)")
    return 0 if not fails else 1


# --------------------------------------------------------------------------- main


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--self-test"]:
        return self_test()
    p = argparse.ArgumentParser(prog="local-ci.py", description="Run a repo's checks on this machine.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run this system's checks and record the result")
    r.add_argument("--repo")
    r.add_argument("--sha")
    r.add_argument("--post", action="store_true", help="set the local-ci/<os> status on GitHub")
    r.add_argument("--after-push", action="store_true", help="wait for the commit to reach GitHub first")
    r.add_argument("--quiet", action="store_true")
    r.add_argument("--json", action="store_true")
    s = sub.add_parser("status", help="this machine's receipts and GitHub's local-ci statuses for a commit")
    s.add_argument("--repo")
    s.add_argument("--sha")
    s.add_argument("--json", action="store_true")
    c = sub.add_parser("covered", help="for CI: is there a green local-ci/<os> status on this commit?")
    c.add_argument("--repo", required=True)
    c.add_argument("--sha", required=True)
    c.add_argument("--os", required=True)
    i = sub.add_parser("init", help="draft .ws/checks.json from the repo's files")
    i.add_argument("--repo")
    i.add_argument("--write", action="store_true")
    a = p.parse_args(argv)
    return {"run": cmd_run, "status": cmd_status, "covered": cmd_covered, "init": cmd_init}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
