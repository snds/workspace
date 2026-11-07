#!/usr/bin/env python3
"""Run the gate chain safely and honestly on Windows. Does nothing anywhere else.

Two things the fixtures assume stop being true on Windows, and both are dangerous rather than
merely red: Python's home lookup ignores HOME (a fixture's fake home silently becomes the real
one), and a child process is found on the parent's PATH, so a `#!/bin/sh` stub for `gh` is
skipped and the real, logged-in `gh` runs instead. Both were observed: one self-test rebuilt the
real ~/.claude/local-plugins on the Enterprise PC.

enter_sandbox() / chain_env() therefore give the chain a throwaway home with no `gh` login, make
HOME win over USERPROFILE (as git already does), and make a stub on PATH actually intercept.
fixtures/win_shim/sitecustomize.py carries the same patches into every child Python.

Honest skips: a step that needs a symlink and cannot make one exits SKIP_EXIT and prints
SKIP_MARK with the reason. Only is_windows() lets the harness read that as "not failed, not
verified". On macOS and Linux every function here is inert, so no skip can reach CI.

No wall or identity check is touched here: this module changes the test environment only.
"""
from __future__ import annotations

import atexit
import ntpath
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKIP_EXIT = 3
SKIP_MARK = "SKIPPED (Windows):"
WINERROR_NO_SYMLINK_PRIVILEGE = 1314
SANDBOX_ENV = "WS_WIN_SANDBOX"
SHIM_DIR = Path(__file__).resolve().parent / "fixtures" / "win_shim"
SYMLINK_REASON = ("this step's fixtures need symlinks, and this Windows account may not create them "
                  "(WinError 1314). Turn on Developer Mode to run it")
MODE_BITS_REASON = ("Windows has no group or world write bits, so the env-file wall stays closed here "
                    "and the cases that need it open cannot run")
_probe: list = []


def is_windows() -> bool:
    return os.name == "nt"


def symlink_gap() -> str | None:
    """The reason symlinks cannot be made here, or None. Always None off Windows, where a failed
    symlink stays the hard failure it should be."""
    if not is_windows():
        return None
    if not _probe:
        with tempfile.TemporaryDirectory(prefix="ws-symlink-probe-") as d:
            try:
                os.symlink(os.path.join(d, "target"), os.path.join(d, "link"))
                _probe.append(None)
            except OSError:
                _probe.append(SYMLINK_REASON)
    return _probe[0]


def mode_bits_gap() -> str | None:
    return MODE_BITS_REASON if is_windows() else None


def report_skip(reason: str) -> None:
    print(f"{SKIP_MARK} {reason}", flush=True)


def is_skip(returncode, output: str) -> bool:
    """True only for a stated skip on Windows. Off Windows exit 3 keeps meaning not green."""
    return is_windows() and returncode == SKIP_EXIT and SKIP_MARK in (output or "")


def skip_reason(output: str) -> str:
    for line in (output or "").splitlines():
        if SKIP_MARK in line:
            return line.strip()
    return ""


# ------------------------------------------------------------------------- finding programs

def bash_path() -> str | None:
    """The bash that ships with git. Never System32's bash.exe, which is WSL: a different filesystem."""
    candidates = []
    git = shutil.which("git")
    if git:
        g = Path(git).resolve()
        for up in g.parents[:3]:
            candidates += [up / "bin" / "bash.exe", up / "usr" / "bin" / "bash.exe"]
    found = shutil.which("bash")
    if found:
        candidates.append(Path(found))
    for c in candidates:
        if c.is_file() and "system32" not in str(c).lower():
            return str(c)
    return None


def _interpreter(path: str) -> str | None:
    """'sh' or 'python' when `path` starts with a shebang, else None."""
    try:
        with open(path, "rb") as f:
            line = f.readline(200)
    except OSError:
        return None
    if not line.startswith(b"#!"):
        return None
    return "python" if b"python" in line else "sh"


def _find_on_path(name: str, path_value: str) -> str | None:
    """PATH order, as POSIX searches it: a stub earlier on PATH beats the real program later on."""
    exts = [e for e in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";") if e]
    for d in path_value.split(os.pathsep):
        if not d:
            continue
        exact = os.path.join(d, name)
        if os.path.isfile(exact) and _interpreter(exact):
            return exact
        for ext in exts:
            hit = exact + ext
            if os.path.isfile(hit):
                return hit
    return None


def rewrite_argv(args, env, cwd=None):
    """(argv, env) to hand CreateProcess so a command means what it means on POSIX."""
    if not isinstance(args, (list, tuple)) or not args:
        return args, env
    prog = os.fspath(args[0])
    rest = list(args[1:])
    if isinstance(prog, bytes):
        return args, env
    if prog in ("/bin/sh", "/bin/bash", "/usr/bin/bash", "/usr/bin/sh"):
        resolved, kind = prog, "sh-literal"
    elif os.path.dirname(prog):
        resolved = prog if os.path.isabs(prog) else os.path.join(os.fspath(cwd or os.getcwd()), prog)
        kind = _interpreter(resolved) if not os.path.splitext(resolved)[1] else None
    else:
        lookup = (env if env is not None else os.environ).get("PATH", "")
        hit = _find_on_path(prog, lookup)
        if hit is None:
            return args, env
        resolved, kind = hit, (_interpreter(hit) if not os.path.splitext(hit)[1] else None)
    if kind == "python":
        return [sys.executable, resolved, *rest], env
    if kind in ("sh", "sh-literal"):
        bash = bash_path()
        if not bash:
            return args, env
        base = dict(os.environ if env is None else env)
        base["PATH"] = base.get("PATH", "") + os.pathsep + os.path.dirname(bash)  # cat, grep for the stub
        return ([bash, *rest] if kind == "sh-literal" else [bash, resolved, *rest]), base
    return [resolved, *rest], env


# ---------------------------------------------------------------------------------- patches

def _expanduser_home_first(path):
    """HOME wins, as it does on POSIX and in git for Windows; without HOME, the normal lookup."""
    raw = os.fspath(path)
    home = os.environ.get("HOME") if isinstance(raw, str) else None
    if home and (raw == "~" or raw.startswith(("~/", "~\\"))):
        return home + raw[1:]
    return _ORIG_EXPANDUSER(path)


_ORIG_EXPANDUSER = ntpath.expanduser
_ORIG_POPEN_INIT = subprocess.Popen.__init__


def _popen_init(self, args, *a, **kw):
    if not kw.get("shell") and not a:
        args, env = rewrite_argv(args, kw.get("env"), kw.get("cwd"))
        if env is not None:
            kw["env"] = env
    _ORIG_POPEN_INIT(self, args, *a, **kw)


_ORIG_SYMLINK = os.symlink


def _symlink(src, dst, *a, **kw):
    """A missing privilege becomes both an OSError (code that tries a symlink and falls back keeps
    working) and a SkipTest (a unittest case skips, with the reason, instead of erroring)."""
    try:
        return _ORIG_SYMLINK(src, dst, *a, **kw)
    except OSError as exc:
        if getattr(exc, "winerror", None) != WINERROR_NO_SYMLINK_PRIVILEGE:
            raise
        import unittest  # noqa: PLC0415 - only on this path; every child Python loads this module

        class SymlinkGap(OSError, unittest.SkipTest):
            pass

        gap = SymlinkGap(SYMLINK_REASON)
        gap.winerror = WINERROR_NO_SYMLINK_PRIVILEGE
        raise gap from exc


def _skip_on_symlink_privilege(tp, exc, tb):
    if isinstance(exc, OSError) and getattr(exc, "winerror", None) == WINERROR_NO_SYMLINK_PRIVILEGE:
        report_skip(SYMLINK_REASON)
        sys.stdout.flush()
        os._exit(SKIP_EXIT)
    sys.__excepthook__(tp, exc, tb)


def apply_patches() -> None:
    """Idempotent. Inert off Windows."""
    if not is_windows() or subprocess.Popen.__init__ is _popen_init:
        return
    ntpath.expanduser = _expanduser_home_first
    subprocess.Popen.__init__ = _popen_init
    os.symlink = _symlink
    sys.excepthook = _skip_on_symlink_privilege


def _remove_tree(root: str) -> None:
    def clear_read_only(fn, path, _exc):  # git's object files are read-only, and Windows refuses to delete those
        os.chmod(path, 0o700)
        fn(path)

    shutil.rmtree(root, onexc=clear_read_only)


def _outside_profile() -> str | None:
    """Windows' default temp folder sits inside the real profile, and the real-home guard rightly refuses
    anything inside the profile. On POSIX a fixture's temp folder is outside home, so match that."""
    for base in (os.environ.get("ProgramData"), os.environ.get("SystemRoot") and os.path.join(os.environ["SystemRoot"], "Temp")):
        if base and os.path.isdir(base) and os.access(base, os.W_OK):
            try:
                os.rmdir(tempfile.mkdtemp(dir=base, prefix="ws-probe-"))
            except OSError:
                continue
            return base
    return None


def chain_env() -> dict:
    """What every chain step adds to its environment. Empty off Windows. The throwaway home and
    gh config mean a fixture that escapes its own sandbox lands here, never in the real home."""
    if not is_windows():
        return {}
    root = os.environ.get(SANDBOX_ENV)
    if not root or not os.path.isdir(root):
        root = tempfile.mkdtemp(prefix="ws-win-sandbox-", dir=_outside_profile())
        atexit.register(_remove_tree, root)
        os.environ[SANDBOX_ENV] = root
    home, tmp = os.path.join(root, "home"), os.path.join(root, "tmp")
    os.makedirs(home, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    parts = [str(SHIM_DIR)] + [p for p in (os.environ.get("PYTHONPATH") or "").split(os.pathsep) if p]
    return {SANDBOX_ENV: root, "HOME": home, "USERPROFILE": home, "TEMP": tmp, "TMP": tmp,
            "GH_CONFIG_DIR": os.path.join(root, "gh"),
            # Git for Windows' system config sets core.autocrlf=true, which CI's git does not have.
            "GIT_CONFIG_NOSYSTEM": "1",
            "GH_TOKEN": "", "GITHUB_TOKEN": "", "PYTHONPATH": os.pathsep.join(parts)}


def enter_sandbox() -> None:
    """For a process that runs fixtures itself (test-validators). Inert off Windows."""
    if is_windows():
        os.environ.update(chain_env())
        apply_patches()


# --------------------------------------------------------------------------------- self-test

def self_test() -> int:
    fails = []

    def ok(cond, label):
        print(("ok   " if cond else "FAIL ") + label)
        if not cond:
            fails.append(label)

    if not is_windows():
        ok(symlink_gap() is None and mode_bits_gap() is None, "no capability gap can be reported off Windows")
        ok(not is_skip(SKIP_EXIT, f"{SKIP_MARK} x"), "off Windows a stated skip is still not green")
        ok(chain_env() == {}, "no sandbox off Windows")
        before = subprocess.Popen.__init__
        apply_patches()
        ok(subprocess.Popen.__init__ is before, "no patches off Windows")
    else:
        ok(is_skip(SKIP_EXIT, f"x\n{SKIP_MARK} y\n"), "a stated skip is read as a skip")
        ok(not is_skip(SKIP_EXIT, "no mark"), "exit 3 with no stated reason is not a skip")
        ok(not is_skip(1, f"{SKIP_MARK} y"), "a failure that mentions a skip is still a failure")
        env = chain_env()
        ok(env["HOME"].startswith(env[SANDBOX_ENV]) and "users" not in env["HOME"].lower(),
           "the sandbox home is a throwaway outside the profile")
        with tempfile.TemporaryDirectory() as d:
            child = {**os.environ, **env, "HOME": d}
            r = subprocess.run([sys.executable, "-c", "from pathlib import Path; print(Path.home())"],
                               env=child, capture_output=True, text=True, timeout=60)
            ok(r.stdout.strip() == d, f"a child Python takes a fixture's HOME ({r.stdout.strip()})")
            stub = Path(d) / "gh"
            stub.write_text("#!/bin/sh\necho stubbed\n", encoding="utf-8")
            pathed = dict(os.environ, PATH=d + os.pathsep + os.environ.get("PATH", ""))
            argv, _ = rewrite_argv(["gh", "x"], pathed)
            ok(os.path.normcase(argv[-2]) == os.path.normcase(str(stub)), "a stub earlier on PATH beats the real gh")
            if bash_path():
                ok("system32" not in bash_path().lower(), "bash is git's, never WSL's")
                r = subprocess.run([sys.executable, "-c", "import subprocess,sys;"
                                    "print(subprocess.run(['gh','x'],capture_output=True,text=True).stdout)"],
                                   env=dict(pathed, **{k: v for k, v in env.items() if k == "PYTHONPATH"}),
                                   capture_output=True, text=True, timeout=60)
                ok("stubbed" in r.stdout, f"the stub runs in a child ({r.stdout!r} {r.stderr[-200:]!r})")
    print(f"win_compat self-test: {'FAIL' if fails else 'ok'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(self_test() if "--self-test" in sys.argv[1:] else 2)
