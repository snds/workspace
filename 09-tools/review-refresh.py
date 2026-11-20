#!/usr/bin/env python3
"""review-refresh.py — bring a repository up for Sean's review after a merge (set 2026-10-28).

Sean's rule: when something merges, the latest is pulled down and set up for visual and functional
review, whatever that means for the project: installing, compiling, building, launching an app,
starting a server or restarting one that isn't up. This does it from a recipe per repository
(02-shared-references/review-recipes.json), so no session has to work it out again.

    python3 09-tools/review-refresh.py --repo snds/synapse        # pull, build what changed, run
    python3 09-tools/review-refresh.py --path /Users/snds/Projects/synapse
    python3 09-tools/review-refresh.py --all                       # every repo with a recipe
    python3 09-tools/review-refresh.py --repo snds/synapse --dry-run
    python3 09-tools/review-refresh.py --merge-command "gh pr merge 32" --cwd <dir> --notify
    python3 09-tools/review-refresh.py --all --timed --notify     # the 5-minute launchd timer

The --merge-command form is how ws_hook starts it, detached, after an agent's `gh pr merge` (any
surface whose post-tool hook reaches ws_hook). The hook runs the PINNED copy, so the recipes it
follows are the ones adopted with the pin. --timed is the launchd timer
(00-bootstrap/dist/review-refresh.plist, every 5 minutes), for merges made anywhere else: the GitHub
site, a phone, another device. It acts only when a pull brings new commits, so it never reopens an
app Sean has quit and never retries a failed build on its own; a checkout left alone, or a repo
another refresh is already handling, is skipped without a word.

1. **Pull.** The main checkout must be on the recipe's branch with no local changes; otherwise it
   is left alone and the report says why. Then a fast-forward pull, never a merge or a reset.
2. **Build.** Each step runs only when the merge changed a path it names (`when_changed`), counted
   from the last commit that built cleanly, so a failed build is tried again next time.
3. **Pin.** A recipe with `"pin": true` (the workspace's own) also moves the hook pin forward when
   the merge changed pinned files: the PINNED pin_lib.py decides (`lag`, then `agent-pin`), so the
   old code judges the new, and it still refuses unless the checkout is main, clean, forward-only
   and green. Only a merge starts it (Sean's rule: an agent merges only on his OK, so the merge is
   the approval, 2026-10-28); `--repo`, `--path` and `--all` report the lag and leave the pin alone.
4. **Run.** An app is quit and reopened when one of its `after` steps ran, or opened when it isn't
   running. A server is restarted when rebuilt, and started when it isn't answering.
   An app with `"updates": "staged"` (and its `bundle_id`) never runs from the build output: a
   rebuild (its `after` steps include signing) copies the bundle to staged/<App>.app in
   ~/Library/Application Support/snds/updates/<bundle_id>/ and writes staged.json there; an app
   whose running.json says it is listening offers Restart to update itself (only a notification
   here). Otherwise that copy is installed (ditto to a temp sibling, renamed over) to `installed`
   (default ~/Applications/<name>.app) and that copy is opened.

State and logs: ~/.config/snds-workspace/review-refresh/. Exit 0 when everything is up, 1 when a
step failed or the checkout was left alone, 2 for a usage error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECIPES = ROOT / "02-shared-references" / "review-recipes.json"
STATE_DIR = Path.home() / ".config" / "snds-workspace" / "review-refresh"
# How long a refresh waits for another one of the same repo to finish: a full app build (30 min),
# the CLI (20) and a pin with its self-tests (up to 60), with room to spare.
LOCK_WAIT_S = 2 * 60 * 60


# ------------------------------------------------------------------ recipes and repos

def load_recipes(path: Path = RECIPES) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    repos = data.get("repos")
    if not isinstance(repos, dict):
        raise ValueError(f"{path}: no repos")
    return repos


def recipe_problems(name: str, r: dict) -> list[str]:
    out = []
    if not isinstance(r.get("checkout"), str) or not r["checkout"]:
        out.append(f"{name}: checkout is a folder under home")
    steps = [s.get("name") for s in r.get("build", [])]
    for s in r.get("build", []):
        if not s.get("name") or not isinstance(s.get("cmd"), list) or not s["cmd"]:
            out.append(f"{name}: a build step needs a name and a cmd list")
    for x in r.get("run", []):
        if x.get("kind") not in ("app", "server"):
            out.append(f"{name}: run kind {x.get('kind')!r} isn't app or server")
        for a in x.get("after", []):
            if a not in steps:
                out.append(f"{name}: {x.get('name')} runs after {a!r}, which isn't a build step")
        if "updates" in x and (x["updates"] != "staged" or x.get("kind") != "app"):
            out.append(f"{name}: {x.get('name')}: updates is \"staged\", for an app")
        if x.get("updates") == "staged" and x.get("kind") == "app" and not (isinstance(x.get("bundle_id"), str) and x["bundle_id"]):
            out.append(f"{name}: {x.get('name')}: staged updates need a bundle_id")
        if x.get("kind") == "server" and not (x.get("port") or x.get("url")):
            out.append(f"{name}: server {x.get('name')} needs a port or a url to check")
    if not isinstance(r.get("pin", False), bool):
        out.append(f"{name}: pin is true or false")
    return out


def git(cwd: Path, *args: str, timeout: int = 120) -> tuple[int, str]:
    p = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout if p.returncode == 0 else p.stderr).strip()


def repo_of(path: Path) -> str | None:
    """owner/name from a folder's origin remote."""
    rc, url = git(path, "remote", "get-url", "origin")
    if rc != 0:
        return None
    m = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$", url)
    return f"{m.group(1)}/{m.group(2)}" if m else None


_MERGE = re.compile(r"\bgh\s+pr\s+merge\b")


def merged_repos(command: str, cwd: str | None) -> list[str | None]:
    """The repositories a shell command merges pull requests in: one entry per `gh pr merge`, its
    -R/--repo when given, else None (the folder it ran in)."""
    out: list[str | None] = []
    for part in re.split(r"&&|\|\||;|\n", command):
        if not _MERGE.search(part):
            continue
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        repo = None
        for i, w in enumerate(words):
            if w in ("-R", "--repo") and i + 1 < len(words):
                repo = words[i + 1]
            elif w.startswith("--repo="):
                repo = w.split("=", 1)[1]
        out.append(repo)
    return out


def changed_paths(checkout: Path, since: str | None, head: str) -> list[str] | None:
    """Paths changed since a commit, or None when every step should run (no record, or unknown)."""
    if not since or since == head:
        return None if not since else []
    rc, out = git(checkout, "diff", "--name-only", since, head)
    return out.splitlines() if rc == 0 else None


def step_wanted(step: dict, changed: list[str] | None) -> bool:
    if changed is None:
        return True
    want = step.get("when_changed")
    if not want:
        return bool(changed)
    return any(p == w or (w.endswith("/") and p.startswith(w)) for p in changed for w in want)


# ------------------------------------------------------------------ state, locks, logs

def _key(repo: str) -> str:
    return repo.replace("/", "__")


def read_state() -> dict:
    try:
        return json.loads((STATE_DIR / "state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def write_state(state: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_DIR / "state.json.tmp"
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(STATE_DIR / "state.json")


class Lock:
    """One refresh per repository at a time. A second one waits its turn (up to wait_s) and then
    runs, so a merge that lands mid-refresh is still pulled; `waited` says for how long."""

    def __init__(self, repo: str, wait_s: float = 0):
        self.path = STATE_DIR / f"{_key(repo)}.lock"
        self.wait_s = wait_s
        self.waited = 0.0
        self.fd = None

    def __enter__(self):
        import fcntl
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        self.fd = os.open(str(self.path), os.O_RDWR | os.O_CREAT, 0o600)
        start = time.monotonic()
        while True:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.waited = time.monotonic() - start
                break
            except OSError:
                self.waited = time.monotonic() - start
                if self.waited >= self.wait_s:
                    os.close(self.fd)
                    self.fd = None
                    break
                time.sleep(min(2.0, max(0.05, self.wait_s - self.waited)))
        return self.fd is not None

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)


def log_file(repo: str) -> Path:
    d = STATE_DIR / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{_key(repo)}.log"


# ------------------------------------------------------------------ running things

def running(patterns: list[str]) -> bool:
    if not patterns or not shutil.which("pgrep"):
        return False
    return all(subprocess.run(["pgrep", "-f", p], capture_output=True).returncode == 0 for p in patterns)


def listening(port: int) -> list[int]:
    if shutil.which("lsof"):
        p = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"], capture_output=True, text=True)
        return [int(x) for x in p.stdout.split() if x.isdigit()]
    with socket.socket() as s:
        s.settimeout(0.5)
        return [-1] if s.connect_ex(("127.0.0.1", port)) == 0 else []


def answering(x: dict) -> bool:
    if x.get("url"):
        try:
            with urllib.request.urlopen(x["url"], timeout=3) as r:
                return 200 <= r.status < 500
        except Exception:
            return False
    return bool(listening(int(x["port"])))


def wait_for(check, seconds: float) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(1)
    return check()


def run_app(checkout: Path, x: dict, rebuilt: bool, log, home: Path | None = None) -> tuple[bool, str]:
    if x.get("updates") == "staged":
        return run_staged_app(checkout, x, rebuilt, log, home or Path.home())
    procs = x.get("processes", [])
    up = running(procs)
    if up and not rebuilt:
        return True, f"{x['name']} is running the current build"
    bundle = checkout / x["bundle"]
    if not bundle.exists():
        return False, f"{x['name']}: {bundle} isn't there to open"
    if sys.platform != "darwin":
        return False, f"{x['name']}: opening an app is only set up for macOS"
    if up:
        subprocess.run(["osascript", "-e", f'quit app "{x["name"]}"'], capture_output=True, timeout=30)
        time.sleep(2)
        for p in procs:
            subprocess.run(["pkill", "-TERM", "-f", p], capture_output=True)
        wait_for(lambda: not any(subprocess.run(["pgrep", "-f", p], capture_output=True).returncode == 0 for p in procs), 15)
    subprocess.run(["open", str(bundle)], capture_output=True, timeout=30)
    ok = wait_for(lambda: running(procs), x.get("wait_s", 30)) if procs else True
    verb = "reopened on the new build" if up else "opened"
    log(f"{x['name']}: {verb}" + ("" if ok else " but isn't running"))
    return ok, f"{x['name']} {verb}" if ok else f"{x['name']} was opened but isn't running"


# ------------------------------------------------------------------ staged updates (the app picks them up)
# A run entry with "updates": "staged" (Synapse) never runs from the build output. A rebuild copies
# the (signed) bundle to <updates>/staged/<App>.app, since the next build rewrites the output in place,
# and writes staged.json pointing at that copy; a listening app offers Restart to update, anything else is installed to
# ~/Applications and opened from there. The OS calls go through _os and is_mac so the self-test can fake them.

_os = subprocess.run


def is_mac() -> bool:
    return sys.platform == "darwin"


def updates_dir(home: Path, bundle_id: str) -> Path:
    return home / "Library" / "Application Support" / "snds" / "updates" / bundle_id


def installed_path(home: Path, x: dict) -> Path:
    where = x.get("installed") or f"~/Applications/{x['name']}.app"
    return home / where[2:] if where.startswith("~/") else Path(where)


def app_version(checkout: Path) -> str:
    for conf in [checkout / "src-tauri" / "tauri.conf.json", *sorted(checkout.glob("*/src-tauri/tauri.conf.json"))]:
        try:
            v = json.loads(conf.read_text(encoding="utf-8")).get("version")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(v, str) and re.fullmatch(r"\d+\.\d+\.\d+\S*", v):
            return v
    return "0.0.0"


def staged_record(checkout: Path, x: dict, bundle: Path) -> dict:
    rc, out = git(checkout, "log", "-1", "--format=%H %ct")
    sha, ct = out.split() if rc == 0 else ("", "0")
    utc = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))
    return {"schema": 1, "app": x["name"], "bundle": str(bundle.resolve()), "commit": sha,
            "commit_time": utc(int(ct)), "built_at": utc(time.time()), "version": app_version(checkout)}


def write_staged(folder: Path, record: dict) -> Path:
    """staged.json, atomically: a temp file in the same folder, then a rename."""
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / f".staged.json.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, folder / "staged.json")
    return folder / "staged.json"


def app_listening(folder: Path) -> bool:
    """The running app takes staged builds itself: running.json exists, local_updates is true, pid is alive."""
    try:
        info = json.loads((folder / "running.json").read_text(encoding="utf-8"))
        pid = int(info.get("pid", 0))
    except (OSError, ValueError, TypeError, AttributeError):
        return False
    if info.get("local_updates") is not True or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    except OSError:
        return False
    return True


def install_bundle(src: Path, dest: Path) -> tuple[bool, str]:
    """ditto the bundle to a temp sibling of dest, then rename it into place over the old one."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    new, old = dest.with_name(f"{dest.name}.new-{os.getpid()}"), dest.with_name(f"{dest.name}.old-{os.getpid()}")
    for leftover in (new, old):
        shutil.rmtree(leftover, ignore_errors=True)
    p = _os(["ditto", str(src), str(new)], capture_output=True, text=True, timeout=600)
    if p.returncode != 0 or not new.exists():
        shutil.rmtree(new, ignore_errors=True)
        return False, (p.stderr or "").strip() or f"ditto exit {p.returncode}"
    try:
        if dest.exists():
            os.replace(dest, old)
        os.replace(new, dest)
    except OSError as e:
        if old.exists() and not dest.exists():
            os.replace(old, dest)
        shutil.rmtree(new, ignore_errors=True)
        return False, str(e)
    shutil.rmtree(old, ignore_errors=True)
    return True, ""


def run_staged_app(checkout: Path, x: dict, rebuilt: bool, log, home: Path) -> tuple[bool, str]:
    procs = x.get("processes", [])
    up = running(procs)
    if up and not rebuilt:
        return True, f"{x['name']} is running the current build"
    bundle, target = checkout / x["bundle"], installed_path(home, x)
    if not is_mac():
        return False, f"{x['name']}: opening an app is only set up for macOS"
    if rebuilt:
        if not bundle.exists():
            return False, f"{x['name']}: {bundle} isn't there to stage"
        folder = updates_dir(home, x["bundle_id"])
        copy = folder / "staged" / bundle.name
        done, why = install_bundle(bundle, copy)
        if not done:
            log(f"{x['name']}: staging to {copy} failed: {why}")
            return False, f"{x['name']}: couldn't stage the build in {copy} ({why})"
        write_staged(folder, staged_record(checkout, x, copy))
        log(f"{x['name']}: staged {bundle} as {copy}")
        if app_listening(folder):
            return True, f"{x['name']} has an update ready. Restart it when you like."
    if up:
        _os(["osascript", "-e", f'quit app "{x["name"]}"'], capture_output=True, timeout=30)
        time.sleep(2)
        for p in procs:
            _os(["pkill", "-TERM", "-f", p], capture_output=True)
        wait_for(lambda: not any(_os(["pgrep", "-f", p], capture_output=True).returncode == 0 for p in procs), 15)
    if rebuilt or not target.exists():
        staged = updates_dir(home, x["bundle_id"]) / "staged" / bundle.name
        src = staged if staged.exists() else bundle
        if not src.exists():
            return False, f"{x['name']}: {bundle} isn't there to install"
        done, why = install_bundle(src, target)
        if not done:
            log(f"{x['name']}: install to {target} failed: {why}")
            return False, f"{x['name']}: couldn't install to {target} ({why})"
        log(f"{x['name']}: installed to {target}")
    _os(["open", str(target)], capture_output=True, timeout=30)
    ok = wait_for(lambda: running(procs), x.get("wait_s", 30)) if procs else True
    verb = "reopened on the new build" if up else "opened"
    log(f"{x['name']}: {verb} from {target}" + ("" if ok else " but isn't running"))
    return ok, f"{x['name']} {verb}" if ok else f"{x['name']} was opened but isn't running"


def run_server(checkout: Path, x: dict, rebuilt: bool, repo: str, log) -> tuple[bool, str]:
    up = answering(x)
    if up and not rebuilt:
        return True, f"{x['name']} is answering"
    if up and x.get("port"):
        for pid in listening(int(x["port"])):
            if pid > 0:
                try:
                    os.kill(pid, 15)
                except OSError:
                    pass
        wait_for(lambda: not answering(x), 15)
    cwd = checkout / x.get("cwd", ".")
    out = open(STATE_DIR / "logs" / f"{_key(repo)}.{re.sub(r'[^A-Za-z0-9]+', '-', x['name'])}.log", "ab")
    subprocess.Popen(x["cmd"], cwd=cwd, stdout=out, stderr=out, stdin=subprocess.DEVNULL, start_new_session=True)
    ok = wait_for(lambda: answering(x), x.get("wait_s", 60))
    where = x.get("url") or f"port {x['port']}"
    verb = "restarted on the new build" if up else "started"
    log(f"{x['name']}: {verb} ({where})" + ("" if ok else ", not answering yet"))
    return ok, f"{x['name']} {verb}, at {where}" if ok else f"{x['name']} was started but isn't answering at {where}"


# ------------------------------------------------------------------ one repository

def pinned_pin_lib(home: Path) -> Path:
    return home / ".config" / "snds-workspace" / "lib" / "current" / "00-bootstrap" / "doctor" / "pin_lib.py"


def repin(checkout: Path, home: Path, approved: str | None, dry_run: bool, log) -> tuple[bool, str]:
    """Move the hook pin to the checkout's HEAD when it is behind on pinned files. The pinned
    pin_lib.py does both the check and the pin, so the code being replaced decides."""
    lib = pinned_pin_lib(home)
    if not lib.is_file():
        return False, f"no pinned pin_lib.py at {lib}; a human --install-pin sets the pin up"
    base = [sys.executable, "-I", str(lib)]
    try:
        p = subprocess.run(base + ["lag", "--home", str(home), "--repo", str(checkout), "--json"],
                           capture_output=True, text=True, timeout=120)
        lag = json.loads(p.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        return False, f"pin: couldn't read the lag ({e})"
    behind = lag.get("commits_behind_on_pinned_paths", 0)
    if not lag.get("pinned"):
        return False, "pin: nothing is pinned yet; a human --install-pin sets it up"
    if not behind:
        return True, f"pin: current at {str(lag.get('pinned_sha'))[:7]}"
    files = ", ".join(lag.get("changed_paths", [])[:4])
    if not approved:
        return False, (f"pin: {behind} commit(s) behind on pinned files ({files}); it moves on the next "
                       "merge, or run pin_lib.py agent-pin from the pin with Sean's OK")
    if dry_run:
        return True, f"pin: would move forward ({behind} commit(s): {files})"
    log(f"pin: agent-pin ({behind} behind: {files})")
    try:
        p = subprocess.run(base + ["agent-pin", "--repo", str(checkout), "--home", str(home),
                                   "--approved", approved, "--json"],
                           capture_output=True, text=True, timeout=3600)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, f"pin: agent-pin didn't finish ({e})"
    if p.returncode != 0:
        why = (p.stderr or p.stdout).strip().splitlines()
        log(f"pin: refused: {why[-1] if why else p.returncode}")
        return False, f"pin: not moved: {why[-1] if why else f'exit {p.returncode}'}"
    try:
        out = json.loads(p.stdout)
    except ValueError:
        out = {}
    log(f"pin: {str(out.get('from'))[:7]} -> {str(out.get('sha'))[:7]}")
    return True, f"pin: moved {str(out.get('from'))[:7]} -> {str(out.get('sha'))[:7]}"


def refresh(repo: str, r: dict, *, dry_run=False, home: Path | None = None, approved: str | None = None,
            wait_s: float | None = None, timed=False) -> dict:
    checkout = (home or Path.home()) / r["checkout"]
    branch = r.get("branch", "main")
    report = {"repo": repo, "checkout": str(checkout), "ok": True, "pulled": None, "built": [], "skipped": [], "run": [], "notes": []}
    if not (checkout / ".git").exists():
        report.update(ok=False)
        report["notes"].append(f"no checkout at {checkout}")
        return report
    lf = log_file(repo)

    def log(line: str) -> None:
        with lf.open("a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {line}\n")

    lock = Lock(repo, 0 if (dry_run or timed) else (LOCK_WAIT_S if wait_s is None else wait_s))
    with lock as held:
        if not held and timed:
            report["idle"] = True       # another refresh has it; it pulls whatever this one would
            return report
        if not held:
            log(f"gave up after {lock.waited:.0f}s waiting for another refresh of this repo")
            report["ok"] = False
            report["notes"].append(f"another refresh of this repo was still running after {lock.waited:.0f}s; "
                                   "run this again once it's done")
            return report
        if lock.waited >= 1:
            log(f"waited {lock.waited:.0f}s for another refresh of this repo")
            report["notes"].append(f"waited {lock.waited:.0f}s for another refresh to finish")
        # 1. Pull, only when it's safe.
        rc, cur = git(checkout, "rev-parse", "--abbrev-ref", "HEAD")
        rc2, dirty = git(checkout, "status", "--porcelain", "--untracked-files=no")
        safe = rc == 0 and cur == branch and rc2 == 0 and not dirty
        _, before = git(checkout, "rev-parse", "HEAD")
        if not safe and timed:
            report["idle"] = True
            return report
        if not safe:
            report["ok"] = False
            why = f"it's on {cur}, not {branch}" if cur != branch else "it has local changes"
            report["notes"].append(f"left the checkout alone: {why}")
        elif not dry_run:
            rc, out = git(checkout, "pull", "--ff-only", "--quiet", "origin", branch, timeout=300)
            if rc != 0:
                report["ok"] = False
                report["notes"].append(f"pull failed: {out.splitlines()[-1] if out else 'no output'}")
        _, head = git(checkout, "rev-parse", "HEAD")
        report["pulled"] = {"from": before[:7], "to": head[:7]}
        if timed and head == before:
            report["idle"] = True       # nothing new: no build, no reopen, no notification
            return report
        log(f"pull {before[:7]} -> {head[:7]}" + ("" if safe else " (left alone)") + (" (timer)" if timed else ""))

        # 2. Build what the merge changed, counted from the last clean build.
        state = read_state()
        built_at = state.get(repo, {}).get("built")
        changed = changed_paths(checkout, built_at, head)
        ran: set[str] = set()
        failed = False
        for s in r.get("build", []):
            if failed or not step_wanted(s, changed):
                report["skipped"].append(s["name"])
                continue
            if dry_run:
                report["built"].append(s["name"])
                ran.add(s["name"])
                continue
            log(f"build {s['name']}: {' '.join(s['cmd'])}")
            try:
                with lf.open("a", encoding="utf-8") as f:
                    p = subprocess.run(s["cmd"], cwd=checkout / s.get("cwd", "."), stdout=f, stderr=f,
                                       timeout=s.get("timeout_s", 900))
                ok = p.returncode == 0
            except (OSError, subprocess.TimeoutExpired) as e:
                ok = False
                log(f"build {s['name']}: {e}")
            if ok:
                report["built"].append(s["name"])
                ran.add(s["name"])
            else:
                failed = True
                report["ok"] = False
                report["notes"].append(f"{s['name']} failed to build; see {lf}")
        if ran and not dry_run:
            _, touched = git(checkout, "status", "--porcelain", "--untracked-files=no")
            if touched:
                report["ok"] = False
                report["notes"].append("a build step changed tracked files, which will block the next pull "
                                       f"(use a command that doesn't, such as npm ci): {touched.splitlines()[0].strip()}")
        if not failed and not dry_run:
            state.setdefault(repo, {})["built"] = head
            state[repo]["at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            write_state(state)

        # 3. Move the hook pin, for the workspace itself. Never from a checkout left alone.
        if r.get("pin") and safe and not failed:
            ok, what = repin(checkout, home or Path.home(), approved, dry_run, log)
            report["pin"] = what
            report["ok"] = report["ok"] and ok

        # 4. Run it for review. A failed build keeps the old one running.
        for x in r.get("run", []):
            rebuilt = bool(ran & set(x.get("after", [])))
            if dry_run and x.get("updates") == "staged":
                report["run"].append(f"{x['name']}: would " + (
                    f"copy the build to {updates_dir(home or Path.home(), x['bundle_id'])}/staged and write staged.json, then tell "
                    f"the app if it's listening, else install it to {installed_path(home or Path.home(), x)} and open it"
                    if rebuilt else "open the installed copy if not running"))
                continue
            if dry_run:
                report["run"].append(f"{x['name']}: would {'restart' if rebuilt else 'start if not running'}")
                continue
            if x["kind"] == "app":
                ok, what = run_app(checkout, x, rebuilt and not failed, log, home)
            else:
                ok, what = run_server(checkout, x, rebuilt and not failed, repo, log)
            report["run"].append(what)
            report["ok"] = report["ok"] and ok
    return report


def summary(rep: dict) -> str:
    lines = [f"{rep['repo']}: {'ready for review' if rep['ok'] else 'needs a look'}"]
    if rep["pulled"]:
        p = rep["pulled"]
        lines.append(f"  pulled {p['from']} -> {p['to']}" if p["from"] != p["to"] else f"  already at {p['to']}")
    if rep["built"]:
        lines.append(f"  built: {', '.join(rep['built'])}")
    if rep["skipped"]:
        lines.append(f"  unchanged, not rebuilt: {', '.join(rep['skipped'])}")
    lines += [f"  {x}" for x in rep["run"]]
    if rep.get("pin"):
        lines.append(f"  {rep['pin']}")
    lines += [f"  ! {n}" for n in rep["notes"]]
    return "\n".join(lines)


def notify(rep: dict) -> None:
    if sys.platform != "darwin" or not shutil.which("osascript"):
        return
    title = f"{rep['repo']} {'is ready for review' if rep['ok'] else 'needs a look'}"
    body = "; ".join(rep["run"] + ([rep["pin"]] if rep.get("pin") else []) + rep["notes"])[:200] or "nothing to run"
    script = f"display notification {json.dumps(body)} with title {json.dumps(title)}"
    subprocess.run(["osascript", "-e", script], capture_output=True, timeout=10)


# ------------------------------------------------------------------ self-test

def self_test() -> int:
    import tempfile
    fails = 0

    def ok(name, cond, detail=""):
        nonlocal fails
        if not cond:
            fails += 1
        print(f"{'ok ' if cond else 'FAIL'} {name}{'' if cond else ' — ' + str(detail)}")

    ok("a plain merge names no repo", merged_repos("gh pr merge 32 --merge", "/x") == [None])
    ok("-R names the repo", merged_repos("gh pr merge 59 -R snds/workspace --merge", None) == ["snds/workspace"])
    ok("--repo= names the repo", merged_repos("gh pr merge 1 --repo=a/b", None) == ["a/b"])
    ok("each merge in a chain counts",
       merged_repos("gh pr merge 31 --merge && gh pr merge 58 -R snds/workspace --merge && git pull", None) == [None, "snds/workspace"])
    ok("other gh commands don't count", merged_repos("gh pr view 32 && gh pr create --base main", None) == [])
    ok("a folder prefix matches", step_wanted({"when_changed": ["app/"]}, ["app/src/x.tsx"]))
    ok("an exact file matches", step_wanted({"when_changed": ["Cargo.lock"]}, ["Cargo.lock"]))
    ok("an unrelated change doesn't", not step_wanted({"when_changed": ["app/"]}, ["docs/plan/x.md"]))
    ok("no record runs everything", step_wanted({"when_changed": ["app/"]}, None))
    ok("no change runs nothing", not step_wanted({"when_changed": ["app/"]}, []))
    recipes = load_recipes()
    for name, r in recipes.items():
        ok(f"recipe {name} is sound", not recipe_problems(name, r), recipe_problems(name, r))
    ok("a bad recipe is caught", len(recipe_problems("x", {"checkout": "", "build": [{"name": "b"}],
                                                          "run": [{"kind": "tv", "after": ["c"]}, {"kind": "server", "name": "s"}]})) == 5)

    # A real pull and build against a throwaway origin, with a server recipe.
    with tempfile.TemporaryDirectory() as t:
        global STATE_DIR
        keep, STATE_DIR = STATE_DIR, Path(t) / "state"
        try:
            home = Path(t)
            origin, co = home / "origin.git", home / "Projects" / "demo"
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
            subprocess.run(["git", "clone", "-q", str(origin), str(co)], check=True, capture_output=True)
            g = ["-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
            (co / "app").mkdir()
            (co / "app" / "a.txt").write_text("1")
            subprocess.run(["git", "-C", str(co), *g, "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(co), *g, "commit", "-qm", "one"], check=True)
            subprocess.run(["git", "-C", str(co), "push", "-q", "origin", "main"], check=True, capture_output=True)
            port = 0
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            r = {"checkout": "Projects/demo", "branch": "main",
                 "build": [{"name": "stamp", "cmd": [sys.executable, "-c", "open('built','a').write('x')"], "when_changed": ["app/"]},
                           {"name": "docs", "cmd": [sys.executable, "-c", "open('docs','a').write('x')"], "when_changed": ["docs/"]}],
                 "run": [{"kind": "server", "name": "web", "cmd": [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                          "port": port, "after": ["stamp"], "wait_s": 20}]}
            ok("the test recipe is sound", not recipe_problems("demo", r), recipe_problems("demo", r))
            rep = refresh("t/demo", r, home=home)
            ok("first refresh builds everything and starts the server", rep["ok"] and rep["built"] == ["stamp", "docs"]
               and "started" in rep["run"][0], rep)
            rep = refresh("t/demo", r, home=home)
            ok("nothing new: no build, the server is left running", rep["ok"] and rep["built"] == []
               and "is answering" in rep["run"][0], rep)
            # Another clone pushes an app change; the refresh pulls it and rebuilds only that.
            other = home / "other"
            subprocess.run(["git", "clone", "-q", str(origin), str(other)], check=True, capture_output=True)
            (other / "app" / "a.txt").write_text("2")
            subprocess.run(["git", "-C", str(other), *g, "commit", "-qam", "two"], check=True)
            subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"], check=True, capture_output=True)
            rep = refresh("t/demo", r, home=home)
            ok("a merge is pulled, its step rebuilt, the server restarted",
               rep["ok"] and rep["built"] == ["stamp"] and rep["skipped"] == ["docs"] and "restarted" in rep["run"][0], rep)
            ok("the pull fast-forwarded", (co / "app" / "a.txt").read_text() == "2")
            (co / "app" / "a.txt").write_text("local edit")
            rep = refresh("t/demo", r, home=home)
            ok("local changes leave the checkout alone", not rep["ok"] and "local changes" in rep["notes"][0], rep)
            (co / "app" / "a.txt").write_text("2")

            # A refresh that arrives while another runs waits its turn, then runs.
            import threading
            other_run = Lock("t/demo")
            other_run.__enter__()
            threading.Timer(1.5, other_run.__exit__, args=(None, None, None)).start()
            rep = refresh("t/demo", r, home=home, wait_s=30)
            ok("a refresh during another one waits, then runs", rep["ok"] and rep["pulled"] is not None
               and any(n.startswith("waited ") for n in rep["notes"]), rep)
            other_run = Lock("t/demo")
            other_run.__enter__()
            try:
                rep = refresh("t/demo", r, home=home, wait_s=0.3)
            finally:
                other_run.__exit__(None, None, None)
            ok("one that waits too long gives up and says so", not rep["ok"] and rep["pulled"] is None
               and "still running" in rep["notes"][0], rep)

            # The timer: quiet unless a pull brings something new.
            rep = refresh("t/demo", r, home=home, timed=True)
            ok("the timer with nothing new does nothing", rep.get("idle") and rep["built"] == [] and rep["run"] == [], rep)
            (other / "app" / "a.txt").write_text("3")
            subprocess.run(["git", "-C", str(other), *g, "commit", "-qam", "three"], check=True)
            subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"], check=True, capture_output=True)
            rep = refresh("t/demo", r, home=home, timed=True)
            ok("the timer pulls a merge made elsewhere, rebuilds and restarts", not rep.get("idle") and rep["ok"]
               and rep["built"] == ["stamp"] and "restarted" in rep["run"][0], rep)
            held = Lock("t/demo")
            held.__enter__()
            try:
                rep = refresh("t/demo", r, home=home, timed=True)
            finally:
                held.__exit__(None, None, None)
            ok("the timer skips a repo another refresh is handling", rep.get("idle") and rep["pulled"] is None, rep)
            subprocess.run(["git", "-C", str(co), "switch", "-qc", "side"], check=True)
            rep = refresh("t/demo", r, home=home, timed=True)
            ok("the timer skips a checkout left alone, without a word", rep.get("idle") and not rep["notes"], rep)
            subprocess.run(["git", "-C", str(co), "switch", "-q", "main"], check=True)
            for pid in listening(port):
                if pid > 0:
                    os.kill(pid, 15)

            # Staged updates: the OS calls are faked; the pull, build and files are real.
            global _os, running, is_mac
            keep_os = (_os, running, is_mac)
            calls_os: list[list[str]] = []
            app_up = {"v": False}

            def fake_os(cmd, **kw):
                calls_os.append(cmd)
                if cmd[0] == "ditto":
                    shutil.copytree(cmd[1], cmd[2])
                if cmd[0] == "open":
                    app_up["v"] = True
                return subprocess.CompletedProcess(cmd, 0, "", "")

            _os, running, is_mac = fake_os, (lambda pats: app_up["v"]), (lambda: True)
            try:
                (co / "app" / "src-tauri").mkdir(parents=True)
                (co / "app" / "src-tauri" / "tauri.conf.json").write_text('{"version": "1.2.3"}')
                make = "import os; os.makedirs('out/Demo.app/Contents', exist_ok=True); open('out/Demo.app/Contents/stamp','w').write(open('app/a.txt').read())"
                sr = {"checkout": "Projects/demo", "branch": "main",
                      "build": [{"name": "the app", "cmd": [sys.executable, "-c", make], "when_changed": ["app/"]},
                                {"name": "sign", "cmd": [sys.executable, "-c", "import os, sys; sys.exit(os.path.exists('nosign'))"],
                                 "when_changed": ["app/"]}],
                      "run": [{"kind": "app", "name": "Demo", "bundle": "out/Demo.app", "updates": "staged",
                               "bundle_id": "t.demo", "processes": ["Demo.app/Contents/MacOS/demo"], "after": ["the app", "sign"], "wait_s": 2}]}
                ok("a staged recipe is sound", not recipe_problems("s", sr), recipe_problems("s", sr))
                bad = {**sr, "run": [{**sr["run"][0], "bundle_id": ""}, {"kind": "server", "name": "w", "port": 1, "updates": "staged"}]}
                ok("staged needs a bundle_id and an app", len(recipe_problems("s", bad)) == 2, recipe_problems("s", bad))
                folder = updates_dir(home, "t.demo")
                installed = home / "Applications" / "Demo.app"
                rep = refresh("t/app", sr, home=home, dry_run=True)
                ok("a staged dry run says what it would do and writes nothing", rep["ok"] and "would copy the build" in rep["run"][0]
                   and not folder.exists() and not installed.exists() and not calls_os, (rep, calls_os))
                rep = refresh("t/app", sr, home=home)
                st = json.loads((folder / "staged.json").read_text()) if (folder / "staged.json").exists() else {}
                _, sha = git(co, "rev-parse", "HEAD")
                ok("a rebuild writes staged.json", st.get("schema") == 1 and st.get("app") == "Demo"
                   and st.get("bundle") == str((folder / "staged" / "Demo.app").resolve()) and st.get("commit") == sha
                   and (folder / "staged" / "Demo.app" / "Contents" / "stamp").read_text() == "3"
                   and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", st.get("commit_time", "")) and
                   re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", st.get("built_at", "")) and st.get("version") == "1.2.3", st)
                ok("not listening: installed with ditto, then the installed copy is opened", rep["ok"]
                   # staged.json holds the resolved path; on macOS the temp folder sits behind a link
                   # (/tmp, /var -> /private/...), so compare resolved paths, not spellings.
                   and [c[0] for c in calls_os] == ["ditto", "ditto", "open"]
                   and str(Path(calls_os[1][1]).resolve()) == st.get("bundle")
                   and calls_os[2] == ["open", str(installed)]
                   and (installed / "Contents" / "stamp").read_text() == "3"
                   and not list(installed.parent.glob("Demo.app.*")), (rep, calls_os))
                # The app now runs and listens; a new merge is staged for it, never quit or reopened.
                (folder / "running.json").write_text(json.dumps({"schema": 1, "pid": os.getpid(), "local_updates": True}))
                (other / "app" / "a.txt").write_text("4")
                subprocess.run(["git", "-C", str(other), *g, "commit", "-qam", "four"], check=True)
                subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"], check=True, capture_output=True)
                calls_os.clear()
                rep = refresh("t/app", sr, home=home)
                _, sha = git(co, "rev-parse", "HEAD")
                st = json.loads((folder / "staged.json").read_text())
                ok("listening: staged, told, not restarted", rep["ok"] and [c[0] for c in calls_os] == ["ditto"]
                   and st["commit"] == sha and (folder / "staged" / "Demo.app" / "Contents" / "stamp").read_text() == "4"
                   and rep["run"] == ["Demo has an update ready. Restart it when you like."]
                   and (installed / "Contents" / "stamp").read_text() == "3", (rep, calls_os))
                # An older build that doesn't listen (pid gone) is quit, the new one installed over it and opened.
                (folder / "running.json").write_text(json.dumps({"schema": 1, "pid": 2 ** 22 + 7, "local_updates": True}))
                (other / "app" / "a.txt").write_text("5")
                subprocess.run(["git", "-C", str(other), *g, "commit", "-qam", "five"], check=True)
                subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"], check=True, capture_output=True)
                calls_os.clear()
                rep = refresh("t/app", sr, home=home)
                ok("not listening while running: quit, installed over the old copy, reopened", rep["ok"]
                   and [c[0] for c in calls_os if c[0] != "pgrep"] == ["ditto", "osascript", "pkill", "ditto", "open"]
                   and calls_os[-1] == ["open", str(installed)] and (installed / "Contents" / "stamp").read_text() == "5"
                   and "reopened" in rep["run"][0], (rep, calls_os))
                # Signing fails: nothing is staged or installed; the running build stays.
                (co / "nosign").write_text("")
                (other / "app" / "a.txt").write_text("6")
                subprocess.run(["git", "-C", str(other), *g, "commit", "-qam", "six"], check=True)
                subprocess.run(["git", "-C", str(other), "push", "-q", "origin", "main"], check=True, capture_output=True)
                calls_os.clear()
                before = (folder / "staged.json").read_text()
                rep = refresh("t/app", sr, home=home)
                ok("a failed signing stages nothing", not rep["ok"] and (folder / "staged.json").read_text() == before
                   and not [c for c in calls_os if c[0] in ("ditto", "open", "osascript")]
                   and (folder / "staged" / "Demo.app" / "Contents" / "stamp").read_text() == "5", (rep, calls_os))
                (co / "nosign").unlink()
            finally:
                _os, running, is_mac = keep_os
                shutil.rmtree(co / "app" / "src-tauri", ignore_errors=True)

            # The pin step, against a stand-in for the pinned pin_lib.py.
            fake = pinned_pin_lib(home)
            fake.parent.mkdir(parents=True)
            calls = home / "calls"
            fake.write_text(
                "import json, os, sys\n"
                f"calls = {str(calls)!r}\n"
                "if sys.argv[1] == 'lag':\n"
                "    n = int(open(calls + '.behind').read())\n"
                "    print(json.dumps({'pinned': True, 'pinned_sha': 'a' * 40,\n"
                "                      'commits_behind_on_pinned_paths': n, 'changed_paths': ['09-tools/ws_hook.py'] * n}))\n"
                "else:\n"
                "    open(calls, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
                "    if os.path.exists(calls + '.refuse'):\n"
                "        print('pin refused: checks failed at HEAD', file=sys.stderr); sys.exit(4)\n"
                "    print(json.dumps({'from': 'a' * 40, 'sha': 'b' * 40}))\n")
            subprocess.run(["git", "-C", str(co), "checkout", "-q", "--", "."], check=True)
            pr = {"checkout": "Projects/demo", "branch": "main", "pin": True}
            ok("a pin recipe is sound", not recipe_problems("w", pr), recipe_problems("w", pr))
            ok("pin must be true or false", recipe_problems("w", {**pr, "pin": "yes"}) == ["w: pin is true or false"])
            Path(str(calls) + ".behind").write_text("0")
            rep = refresh("t/w", pr, home=home, approved="merged")
            ok("a current pin is left alone", rep["ok"] and "current" in rep["pin"] and not calls.exists(), rep)
            Path(str(calls) + ".behind").write_text("1")
            rep = refresh("t/w", pr, home=home)
            ok("without a merge the lag is reported, not pinned", not rep["ok"] and "behind" in rep["pin"]
               and not calls.exists(), rep)
            rep = refresh("t/w", pr, home=home, approved="merged", dry_run=True)
            ok("a dry run says it would pin", rep["ok"] and "would move" in rep["pin"] and not calls.exists(), rep)
            rep = refresh("t/w", pr, home=home, approved="merged on Sean's OK")
            argv = json.loads(calls.read_text().splitlines()[-1]) if calls.exists() else []
            ok("after a merge the pinned code pins, with the merge as the approval",
               rep["ok"] and "moved aaaaaaa -> bbbbbbb" in rep["pin"] and argv[:1] == ["agent-pin"]
               and argv[argv.index("--approved") + 1] == "merged on Sean's OK", (rep, argv))
            Path(str(calls) + ".refuse").write_text("")
            rep = refresh("t/w", pr, home=home, approved="merged")
            ok("a refusal is reported, not hidden", not rep["ok"] and "refused" in rep["pin"], rep)
            (co / "app" / "a.txt").write_text("local edit")
            n = len(calls.read_text().splitlines())
            rep = refresh("t/w", pr, home=home, approved="merged")
            ok("a checkout left alone isn't pinned", "pin" not in rep and len(calls.read_text().splitlines()) == n, rep)
        finally:
            STATE_DIR = keep
    print(f"{'all passed' if fails == 0 else f'{fails} failed'}")
    return 1 if fails else 0


# ------------------------------------------------------------------ main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", help="owner/name, as in the recipes")
    ap.add_argument("--path", help="a folder in the repository")
    ap.add_argument("--all", action="store_true", help="every repository with a recipe")
    ap.add_argument("--merge-command", help="the shell command that merged (ws_hook passes it)")
    ap.add_argument("--cwd", help="the folder that command ran in")
    ap.add_argument("--dry-run", action="store_true", help="say what would happen; pull, build and run nothing")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--notify", action="store_true", help="a macOS notification when done")
    ap.add_argument("--timed", action="store_true",
                    help="the launchd timer: act only on new commits, skip busy or left-alone checkouts, stay quiet")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    try:
        recipes = load_recipes()
    except (OSError, ValueError) as e:
        print(f"review-refresh: {e}", file=sys.stderr)
        return 2
    wanted: list[str] = []
    if a.all:
        wanted = list(recipes)
    elif a.repo:
        wanted = [a.repo]
    elif a.path:
        r = repo_of(Path(a.path))
        if not r:
            print(f"review-refresh: {a.path} has no origin remote", file=sys.stderr)
            return 2
        wanted = [r]
    elif a.merge_command:
        for r in merged_repos(a.merge_command, a.cwd):
            r = r or (repo_of(Path(a.cwd)) if a.cwd else None)
            if r and r not in wanted:
                wanted.append(r)
    else:
        ap.print_usage(sys.stderr)
        return 2
    reports = []
    for repo in wanted:
        r = recipes.get(repo)
        if r is None:
            reports.append({"repo": repo, "ok": False, "pulled": None, "built": [], "skipped": [], "run": [],
                            "notes": [f"no recipe in {RECIPES.relative_to(ROOT)}: work out how this repo is "
                                      "brought up for review, do it, and add its recipe"]})
            continue
        problems = recipe_problems(repo, r)
        if problems:
            reports.append({"repo": repo, "ok": False, "pulled": None, "built": [], "skipped": [], "run": [], "notes": problems})
            continue
        approved = (f"merged by an agent on Sean's OK (an agent merges only on it): {a.merge_command.strip()[:150]}"
                    if a.merge_command else None)
        reports.append(refresh(repo, r, dry_run=a.dry_run, approved=approved, timed=a.timed))
    if a.timed:
        reports = [x for x in reports if not x.get("idle")]
    for rep in reports:
        if a.notify and not a.dry_run:
            notify(rep)
    if reports or not a.timed:
        print(json.dumps(reports, indent=2) if a.json else "\n".join(summary(x) for x in reports))
    return 0 if all(x["ok"] for x in reports) else 1


if __name__ == "__main__":
    sys.exit(main())
