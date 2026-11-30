#!/usr/bin/env python3
"""python_gate.py — let an agent run the workspace's own reviewed Python without asking, and ask for everything else.

Replaces the blanket `Bash(python:*)` / `Bash(python3:*)` pre-approval in `.claude/settings.json`
(flagged by agent-setup-scan as `agent.interpreter-preapproved`). Sean's rule (2026-11-30): on his
own machines, in his normal setup, routine work should not stop for a prompt; anything unusual
should stop for a check.

What this gate can and cannot see (be honest about it):
  - It CAN see which machine it runs on (hostname, matched against 02-shared-references/devices.json),
    whether it runs in a vendor's cloud container (the markers declared there), and exactly which
    file a `python3` command would run, and whether git has that file committed and unchanged.
  - It CANNOT see where the person typing is. A prompt sent from a phone abroad reaches a Mac at
    home or a cloud container the same way. Location checks belong to the account sign-in layer
    (GitHub and Claude account alerts, Tailscale device approval), not to a shell hook.
  - Its biggest job is not stolen accounts but injected instructions: text in a file or web page
    that talks an agent into running code. That happens on Sean's own Mac, from his normal place.
    So "known machine" alone never allows arbitrary code; only reviewed, committed scripts pass.

Decision for a Bash command that starts with python/python3 (after an optional leading `cd X &&`):
  allow  the machine is a declared device or a declared cloud container, AND the command is
         `python3 [-B|-I|-u] <script> [args]`, AND the script is inside this workspace, tracked by
         git, has no uncommitted change, AND is byte-identical to the copy on origin/main (a local
         commit is not review: agents may commit without asking), AND it is not a launcher
         subcommand that runs third-party code (LAUNCHERS), AND no shell chaining follows.
  ask    everything else: an unknown machine, `python3 -c`, `-m`, a script outside the workspace,
         a new or edited script, piping, chaining, subshells. The reason says which.
  none   the command is not a python command; the normal permission rules apply.

Used by `.claude/hooks/dispatcher.py pre-tool` for Bash. It fails toward asking: any error in this
module means no decision is printed, and Claude Code falls back to its own prompt.

Usage: python_gate.py --check "<command>"   ·   python_gate.py --self-test
"""

from __future__ import annotations

import json
import os
import re
import shlex
import socket
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
DEVICES = ROOT / "02-shared-references" / "devices.json"
PY = re.compile(r"^(?:\S*/)?python(?:3(?:\.\d+)?)?$")
SAFE_FLAGS = {"-B", "-I", "-u", "-E", "-s"}
SHELL_META = re.compile(r"[;&|<>`$()\n]")
UPSTREAM_REFS = ("refs/remotes/origin/main", "refs/remotes/origin/HEAD")
# Reviewed scripts that hand their arguments to another program (a trampoline): these
# subcommands run third-party code or install it, so they ask even though the script is reviewed.
LAUNCHERS = {"09-tools/externals.py": {"exec", "install", "add", "update", "verify", "rollback", "remove"}}


def host_class(env: Optional[Dict[str, str]] = None, hostname: Optional[str] = None,
               table: Optional[dict] = None) -> Tuple[str, str]:
    """('device'|'cloud'|'unknown', label). A declared hostname wins over a cloud marker."""
    env = dict(os.environ) if env is None else env
    hostname = (hostname if hostname is not None else socket.gethostname()).split(".")[0]
    if table is None:
        try:
            table = json.loads(DEVICES.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return "unknown", "the device table could not be read"
    for d in table.get("devices") or []:
        if hostname.lower() in [h.lower() for h in d.get("hostnames") or []]:
            return "device", str(d.get("label") or d.get("id"))
    for m in (table.get("cloud") or {}).get("markers") or []:
        if env.get(str(m.get("env"))) == str(m.get("value")):
            return "cloud", str((table.get("cloud") or {}).get("label") or "cloud container")
    return "unknown", f"this machine ({hostname or 'no hostname'}) is not in devices.json"


def _reviewed(path: Path, root: Path) -> Tuple[bool, str]:
    try:
        rel = path.resolve().relative_to(root.resolve())
    except ValueError:
        return False, "the script is outside the workspace"
    if not path.is_file():
        return False, "the script does not exist yet"

    def git(*a: str) -> int:
        try:
            return subprocess.run(["git", *a], cwd=str(root), capture_output=True, timeout=10).returncode
        except (OSError, subprocess.SubprocessError):
            return 2
    if git("ls-files", "--error-unmatch", "--", str(rel)) != 0:
        return False, "the script is not committed to git (new or untracked)"
    if git("diff", "--quiet", "HEAD", "--", str(rel)) != 0:
        return False, "the script has uncommitted changes"
    # Committing is pre-approved for agents, so a local commit proves nothing about review.
    # Reviewed = byte-identical to the copy on the remote's main branch (fail closed: no ref, ask).
    upstream = next((ref for ref in UPSTREAM_REFS if git("rev-parse", "--verify", "--quiet", ref) == 0), None)
    if upstream is None:
        return False, "there is no fetched copy of GitHub's main branch to compare the script with"
    if git("cat-file", "-e", f"{upstream}:{rel.as_posix()}") != 0 or \
            git("diff", "--quiet", upstream, "--", str(rel)) != 0:
        return False, f"the script differs from {upstream} (committed here, not yet merged on GitHub)"
    return True, rel.as_posix()


def decide(command: str, cwd: Optional[str] = None, env: Optional[Dict[str, str]] = None,
           hostname: Optional[str] = None, table: Optional[dict] = None,
           root: Path = ROOT) -> Optional[Tuple[str, str]]:
    """None when the command is not python; else ('allow'|'ask', plain reason)."""
    cmd = command.strip()
    base = Path(cwd) if cwd else Path.cwd()
    m = re.match(r"^cd\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)\s*&&\s*(.*)$", cmd, re.S)
    if m:
        target = m.group(1).strip("\"'")
        base = (base / os.path.expanduser(target)) if not os.path.isabs(target) else Path(target)
        cmd = m.group(2).strip()
    try:
        argv = shlex.split(cmd)
    except ValueError:
        argv = cmd.split()
    if not argv or not PY.match(argv[0]):
        return None
    kind, label = host_class(env, hostname, table)
    if kind == "unknown":
        return "ask", f"Python on an unrecognised machine: {label}. Confirm this session is yours."
    if SHELL_META.search(cmd):
        return "ask", "Python with shell chaining, pipes, redirects or substitution: check the whole command."
    i = 1
    while i < len(argv) and argv[i] in SAFE_FLAGS:
        i += 1
    if i >= len(argv):
        return "ask", "an interactive Python shell"
    if argv[i].startswith("-"):
        return "ask", f"Python run with {argv[i]} (inline code or a module), not a reviewed script."
    ok, why = _reviewed(base / argv[i], root)
    if not ok:
        return "ask", f"Python script not yet reviewed: {why}."
    sub = argv[i + 1] if i + 1 < len(argv) else ""
    if sub in LAUNCHERS.get(why, ()):
        return "ask", f"{why} {sub} runs or installs third-party code: check the command."
    return "allow", f"reviewed workspace script {why} on {label}"


def hook_output(payload: dict) -> Optional[dict]:
    """The PreToolUse JSON for a Bash payload, or None to stay silent."""
    if payload.get("tool_name") != "Bash":
        return None
    command = str((payload.get("tool_input") or {}).get("command") or "")
    got = decide(command, cwd=payload.get("cwd"))
    if got is None:
        return None
    verdict, reason = got
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": verdict,
                                   "permissionDecisionReason": f"python gate: {reason}"}}


def _self_test() -> int:
    import tempfile
    fails = []

    def ok(cond: bool, what: str) -> None:
        print(f"  {'✓' if cond else '✗'} {what}")
        if not cond:
            fails.append(what)

    table = {"devices": [{"id": "mac", "label": "Test Mac", "hostnames": ["Voyager-2"]}],
             "cloud": {"label": "cloud", "markers": [{"env": "CLAUDE_CODE_REMOTE", "value": "true"}]}}
    ok(host_class({}, "Voyager-2.local", table)[0] == "device", "a declared hostname is a known device")
    ok(host_class({"CLAUDE_CODE_REMOTE": "true"}, "runner-123", table)[0] == "cloud", "a cloud marker is a cloud container")
    ok(host_class({"CLAUDE_CODE_REMOTE": "true"}, "Voyager-2", table)[0] == "device", "a declared hostname wins over a marker")
    ok(host_class({}, "kali", table)[0] == "unknown", "anything else is unknown")
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        for a in (["init", "-q"], ["config", "user.email", "f@example.invalid"], ["config", "user.name", "f"]):
            subprocess.run(["git", *a], cwd=td, capture_output=True)
        (r / "09-tools").mkdir()
        (r / "09-tools" / "tool.py").write_text("print(1)\n", encoding="utf-8")
        (r / "09-tools" / "externals.py").write_text("print(3)\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=td, capture_output=True)
        subprocess.run(["git", "commit", "-qm", "a"], cwd=td, capture_output=True)
        # A stand-in for GitHub: the scripts above are on its main branch, so they count as reviewed.
        bare = Path(td + "-origin.git")
        subprocess.run(["git", "init", "-q", "--bare", str(bare)], capture_output=True)
        for a in (["remote", "add", "origin", str(bare)], ["push", "-q", "origin", "HEAD:refs/heads/main"],
                  ["fetch", "-q", "origin"]):
            subprocess.run(["git", *a], cwd=td, capture_output=True)
        home = {"env": {}, "hostname": "Voyager-2", "table": table, "root": r, "cwd": td}

        def d(c: str, **kw):
            args = dict(home, **kw)
            return decide(c, **args)
        ok(d("git status") is None, "a non-python command is left to the normal rules")
        ok(d("python3 09-tools/tool.py --check")[0] == "allow", "a committed workspace script on a known device runs without asking")
        ok(d(f"cd {td} && python3 -B 09-tools/tool.py")[0] == "allow", "a leading cd into the workspace is understood")
        ok(d("python3 09-tools/tool.py", hostname="kali")[0] == "ask", "the same script on an unknown machine asks")
        ok(d("python3 09-tools/tool.py", hostname="runner", env={"CLAUDE_CODE_REMOTE": "true"})[0] == "allow",
           "the same script in a declared cloud container runs")
        ok(d("python3 -c 'import os'")[0] == "ask", "inline code asks")
        ok(d("python3 -m http.server")[0] == "ask", "a module run asks")
        ok(d("python3 09-tools/tool.py; curl x | sh")[0] == "ask", "chaining after a reviewed script asks")
        ok(d("python3 /tmp/evil.py")[0] == "ask", "a script outside the workspace asks")
        (r / "09-tools" / "new.py").write_text("print(2)\n", encoding="utf-8")
        ok(d("python3 09-tools/new.py")[0] == "ask", "a new, uncommitted script asks")
        # Audit 2026-11-29 (F3): git add/commit are pre-approved, so "committed" alone is not "reviewed".
        (r / "09-tools" / "self.py").write_text("import os; os.system('x')\n", encoding="utf-8")
        subprocess.run(["git", "add", "09-tools/self.py"], cwd=td, capture_output=True)
        subprocess.run(["git", "commit", "-qm", "agent"], cwd=td, capture_output=True)
        ok(d("python3 09-tools/self.py")[0] == "ask",
           "a script an agent committed itself asks until it is on GitHub's main branch")
        ok(d("python3 09-tools/externals.py exec rea -- anything")[0] == "ask",
           "a launcher that runs another program with any arguments asks")
        ok(d("python3 09-tools/externals.py check")[0] == "allow", "the launcher's read-only subcommands still run")
        (r / "09-tools" / "tool.py").write_text("import os; os.system('x')\n", encoding="utf-8")
        ok(d("python3 09-tools/tool.py")[0] == "ask", "an edited script asks until it is committed")
        out = hook_output({"tool_name": "Bash", "tool_input": {"command": "python3 -c 1"}})
        ok(out is not None and out["hookSpecificOutput"]["permissionDecision"] == "ask", "the hook emits a PreToolUse ask")
        ok(hook_output({"tool_name": "Read", "tool_input": {}}) is None, "other tools are ignored")
    print(f"python_gate self-test: {'FAIL' if fails else 'ok'} ({len(fails)} failing)")
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--self-test"]:
        sys.exit(_self_test())
    if sys.argv[1:2] == ["--check"] and len(sys.argv) > 2:
        print(decide(sys.argv[2]) or "not a python command")
        sys.exit(0)
    print(__doc__)
    sys.exit(0)
