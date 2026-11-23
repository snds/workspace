#!/usr/bin/env python3
"""installers.py — explicit, human-run installers with uninstall paths (H24).

  installers.py install NAME[=ARG] [--sha SHA] [--surface S] [--probe] [--plan | --approval FILE]
  installers.py uninstall NAME[=ARG] [--surface S] [--probe] [--plan | --approval FILE]
  installers.py --self-test

`workspace-doctor.sh --install-<name>[=ARG]` / `--uninstall-<name>[=ARG]` exec this with
inherited stdio; the shell reads only the exit code. The unattended doctor never installs.

Names: pin, shims, git-hooks[=block] (H18: the global git lanes include from dist/git/lanes plus one
managed include block in ~/.gitconfig; H11: `=block` also sets ws.pushgate there), identity, claude-overlay, claude-overlay-retire-env,
sandbox-roots, plugin, projects-pointer (~/Projects/AGENTS.md from dist/projects-AGENTS.md),
home-beacon (~/AGENTS.md from dist/user-CLAUDE.md; Cursor ancestor walk), launchd,
mcp=HOST (H21: the workspace MCP server registration for HOST, one of claude-chat-desktop, claude-code
or codex, put in place of the workspace-fs entry it replaces; uninstall restores the file byte for byte,
or, when the host rewrote the file since, restores only the replaced entry and removes ours).

claude-overlay (D-W1-4) installs the overlay env file (~/.config/snds-workspace/claude-overlay.env),
the hooks-only settings keys (with the `ws-hook env-file` SessionStart entry that copies the file into
Claude Code's session env file), the git includes and the Claude gh config. It never removes an
overlay env block already in ~/.claude/settings.json: claude-overlay-retire-env does that, separately,
and only once this device's claude-code probe record shows WS_OVERLAY_CHANNEL from a live Claude shell.
The Codex beacon (~/.codex/AGENTS.md) is a whole-file output of `shims=codex`. A whole-file
Markdown install keeps any `<!-- sy:begin … -->` … `<!-- sy:end … -->` block already in the target
(Synapse's `sy setup codex` writes one at the end), and a whole-file JSON install keeps the hook
entries `sy setup` added (`sy prime …`, `sy sessions hook …`); the doctor's drift check ignores both.

Common contract (every name, both actions):
  1. refuse (exit 4, `installer refused: <reasons>`) unless fds 0 and 1 are TTYs and the
     agent verdict is human+determined. Undetermined, an ImportError of profile_resolve
     or any agent-possible env is a refusal. On the real home the real verdict is always
     consulted and an injected verdict can only tighten (pin_lib's real-home guard).
  2. print a unified diff per target; 3. prompt `Apply? [y/N]`;
  4. back up each existing target to `<target>.ws-bak.<UTC>`;
  5. write atomically and append control/install-log.jsonl;
  6. uninstall restores the backup named by the most recent install-log entry for each
     target byte-for-byte, or removes a file the installer created. `shims --probe` alone may
     also be taken out from under a later layer (the regular shims): only the probe hook entries
     leave the merged file, the log gets a `remove-layer` record and the layers above are rebased.

Runs the workspace app approves (D147; approval.py has the contract):
  --plan          writes nothing (every write primitive refuses for the run) and needs no person: it
                  prints JSON {schema_version, label, action, changes, risk, plan_sha, text}, where
                  text is what the installer would show before asking, plan_sha its fingerprint, and
                  risk APP_RISK's level (the app may run "backed-up" ones on a standing permission).
  --approval FILE the app's approval for that plan_sha stands in for the terminal (steps 1 and 3):
                  no TTY is needed, every agent sign still refuses, the approval is spent on use, and
                  the run refuses if what it would show differs from the approved plan. The log
                  records the approval's id and who gave it (a person, or a standing permission).
  An installer that would first install another (shims without a pin) refuses in both modes.

Exit codes: 0 applied (or planned with changes) · 1 declined or failed · 2 usage · 3 nothing to do /
source absent · 4 refused (precondition, agent, no TTY, foreign edits, plan changed).

API: run(name, action, *, home, repo, agent_check=None, isatty=None, confirm=None,
now=None, which=None, **seams) -> int. The extra keyword seams (sha, surface, probe,
render_list, app_exists) are optional and default to the CLI behaviour.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import difflib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
VAULT_ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import approval  # noqa: E402 — sibling module (D147)
import merge_settings  # noqa: E402 — sibling module, same directory
import pin_lib  # noqa: E402

NAMES = ("pin", "shims", "git-hooks", "identity", "claude-overlay", "claude-overlay-retire-env",
         "claude-permissions", "sandbox-roots", "plugin", "projects-pointer", "home-beacon",
         "user-skills", "launchd", "mcp")
ACTIONS = ("install", "uninstall")
# D147: how far the workspace app may go without asking. "backed-up": a person may let it run on its
# own (each write is backed up and undoable). "walls": it shapes identities, credentials, hooks or
# agent permissions, so the app asks every time. A name missing here counts as "walls".
APP_RISK = {"plugin": "backed-up", "projects-pointer": "backed-up", "home-beacon": "backed-up",
            "user-skills": "backed-up", "launchd": "backed-up"}
# Cursor scripts retired in wave 0 (T1 archives the dist copies). Installed copies are
# removed, with a backup, by `--uninstall-shims=cursor`.
RETIRED_CURSOR_SCRIPTS = ("cursor-prompt-route.sh", "cursor-reassert.sh",
                          "cursor-sessionend.sh", "cursor-subagent-stop.sh")
LAUNCHD_LABEL = "design.snds.workspace-doctor"
# The review refresh's 5-minute timer (2026-10-29): merges made off an agent shell are pulled, built
# and reopened for review. Installed and removed with the doctor's timer, as one component.
REFRESH_LAUNCHD_LABEL = "design.snds.review-refresh"
UPKEEP_LAUNCHD_LABEL = "design.snds.workspace-upkeep"  # nightly upkeep (09-tools/upkeep.py), 2026-11-22
OVERLAY_OUTPUT_ID = "claude-user-fragment"
# D-W1-4: the overlay itself is the env-file output, installed here and copied into Claude Code's
# session env file by the `ws-hook env-file` SessionStart registration.
OVERLAY_ENV_OUTPUT_ID = "claude-overlay-env"
OVERLAY_ENV_FILE = "claude-overlay.env"                  # under ws_paths()["base"]
OVERLAY_CHANNEL_NAME = "WS_OVERLAY_CHANNEL"               # set only by the env-file channel
ENV_FILE_HOOK = "ws-hook env-file"
# The env names the overlay owns, in any channel. The leak refusal and the settings-env retire use
# exactly these; every other env name is left alone.
OVERLAY_ENV_MARKERS = ("WS_CLAUDE_OVERLAY", "WS_SURFACE_FAMILY", OVERLAY_CHANNEL_NAME, "GH_CONFIG_DIR")
OVERLAY_GIT_CONFIG_RE = re.compile(r"^GIT_CONFIG_(?:COUNT|KEY_[0-9]+|VALUE_[0-9]+)$")
# The overlay goes into the file this surfaces.json layer installs. Every non-Claude host in
# its loaded_by list that is installed here needs a clean probe record first.
OVERLAY_LAYER_ID = "claude-user"
CLAUDE_FAMILY = "claude"
SURFACE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
PROBES_DIR = "02-shared-references/probes"
HOOK_SCRIPT_RE = re.compile(r"(?:\$HOME|~)/\.claude/hooks/([A-Za-z0-9._-]+\.sh)")
RENDER_TIMEOUT = 30
# H21: hosts that take the workspace MCP registration (render_shims outputs with install_mode mcp-servers).
MCP_HOSTS = ("claude-chat-desktop", "claude-code", "codex")
STABLE_PYTHON = "/usr/bin/python3"
MCP_MODE = "mcp-servers"
# A lower layer taken out from under another installer's layer (probe hooks under the shims).
REMOVE_LAYER = "remove-layer"


class InstallerError(Exception):
    """Aborted without writing (exit 1)."""


class MissingSource(Exception):
    """Nothing to install: the source is absent in this wave (exit 3)."""


RefusedError = pin_lib.RefusedError


# --------------------------------------------------------------------------- context

class Ctx:
    def __init__(self, name, arg, action, *, home, repo, agent_check, confirm, now, which,
                 sha, surface, probe, render_list, app_exists):
        self.name, self.arg, self.action = name, arg, action
        self.home, self.repo = Path(home), Path(repo)
        self.agent_check = agent_check
        self.confirm = confirm or _default_confirm
        self.now = now
        self.which = which or shutil.which
        self.sha = sha
        self.surface = surface
        self.probe = bool(probe)
        self.render_list = render_list
        self.app_exists = app_exists or (lambda p: Path(p).exists())
        self.real = pin_lib.is_real_home(self.home)

    def utc(self) -> dt.datetime:
        n = self.now() if callable(self.now) else self.now
        return n or dt.datetime.now(dt.timezone.utc)

    def stamp(self) -> str:
        return self.utc().strftime("%Y%m%dT%H%M%SZ")

    def ts(self) -> str:
        return self.utc().strftime("%Y-%m-%dT%H:%M:%SZ")

    def paths(self) -> dict:
        return pin_lib.ws_paths(self.home)

    def pr(self):
        return pin_lib._PR_LOADER()

    def label(self) -> str:
        arg = self.arg or (self.sha if self.name == "pin" else None) or (
            self.surface if self.name == "shims" else None)
        lab = f"--install-{self.name}" + (f"={arg}" if arg else "")
        return lab + (" --probe" if self.probe else "")

    def expand(self, p: str):
        """install_path → absolute path under `home`; None for repo-relative (tracked)."""
        if not p:
            return None
        for pre in ("~/", "$HOME/", "${HOME}/"):
            if p.startswith(pre):
                return self.home / p[len(pre):]
        return Path(p) if os.path.isabs(p) else None


def _default_confirm(prompt: str) -> str:
    try:
        return input(prompt)
    except EOFError:
        return ""


def _real_isatty() -> dict:
    return {"stdin": os.isatty(0), "stdout": os.isatty(1)}


# --------------------------------------------------------------------------- preflight

def preflight(home, *, agent_check=None, isatty=None, approved=False) -> list:
    """Every refusal reason for an installer run (empty = allowed). `approved`: the run carries an
    approval from the workspace app (D147), which stands in for the terminal and nothing else."""
    reasons = []
    real = pin_lib.is_real_home(home)
    tty = dict(isatty) if isinstance(isatty, dict) else _real_isatty()
    if real:
        rt = _real_isatty()
        tty = {k: bool(tty.get(k)) and rt[k] for k in ("stdin", "stdout")}
    for fd in ("stdin", "stdout"):
        if not tty.get(fd) and not approved:
            reasons.append(f"no TTY on {fd}")
    judge = pin_lib.app_verdict_reasons if approved else pin_lib.verdict_reasons
    try:
        pr = pin_lib._PR_LOADER()
    except Exception as e:  # noqa: BLE001 — ImportError or any error refuses
        pr = None
        reasons.append(f"profile_resolve unavailable ({type(e).__name__})")
    if real or agent_check is None:
        if pr is not None:
            try:
                reasons += judge(pr.agent_check(), "real")
            except Exception as e:  # noqa: BLE001
                reasons.append(f"real verdict error ({type(e).__name__})")
    if agent_check is not None:
        try:
            reasons += judge(pin_lib._call_verdict(agent_check), "injected")
        except Exception as e:  # noqa: BLE001
            reasons.append(f"injected verdict error ({type(e).__name__})")
    out = []
    for r in reasons:
        if r not in out:
            out.append(r)
    return out


# --------------------------------------------------------------------------- state + diff

def _state(path: Path):
    if os.path.islink(path):
        return ("link", os.readlink(path))
    if path.is_file():
        return ("file", path.read_bytes(), path.stat().st_mode & 0o777)
    return None


def _state_sha(st):
    if st is None:
        return None
    if st[0] == "link":
        return pin_lib.sha256_bytes(("link:" + st[1]).encode("utf-8"))
    return pin_lib.sha256_bytes(st[1])


def _same(a, b) -> bool:
    if a is None or b is None:
        return a is b
    if a[0] != b[0]:
        return False
    if a[0] == "link":
        return a[1] == b[1]
    return a[1] == b[1] and a[2] == b[2]


def _text(st):
    if st is None:
        return []
    if st[0] == "link":
        return [f"-> {st[1]}\n"]
    try:
        return st[1].decode("utf-8").splitlines(True)
    except UnicodeDecodeError:
        return None


def _print_diff(path: Path, old, new) -> None:
    a, b = _text(old), _text(new)
    if a is None or b is None:
        print(f"--- {path}\n+++ {path}\n(binary content differs)")
        return
    lines = list(difflib.unified_diff(a, b, fromfile=str(path) if old else "/dev/null",
                                      tofile=str(path) if new else "/dev/null"))
    if old and new and old[0] == "file" and new[0] == "file" and old[1] == new[1]:
        lines = [f"--- {path}\n", f"+++ {path}\n", f"mode {oct(old[2])} -> {oct(new[2])}\n"]
    sys.stdout.write("".join(lines) if lines else f"(no textual change: {path})\n")
    if lines and not lines[-1].endswith("\n"):
        sys.stdout.write("\n")


def _write_state(path: Path, st) -> None:
    if st is None:
        pin_lib.fs("remove", path)
        return
    pin_lib.fs("mkdir", path.parent, 0o755)
    if st[0] == "link":
        pin_lib.fs("symlink", path, st[1])
    else:
        pin_lib.fs("write", path, st[1], st[2])


def _backup(ctx: Ctx, path: Path, st):
    if st is None:
        return None
    bak = Path(f"{path}.ws-bak.{ctx.stamp()}")
    n = 1
    while os.path.lexists(bak):
        bak = Path(f"{path}.ws-bak.{ctx.stamp()}.{n}")
        n += 1
    _write_state(bak, st)
    return bak


# --------------------------------------------------------------------------- log

def _log_path(ctx: Ctx) -> Path:
    return ctx.paths()["control"] / "install-log.jsonl"


def _pinned_sha(ctx: Ctx):
    try:
        cur = pin_lib.current(home=ctx.home)
        return cur.get("sha") if cur.get("pinned") else None
    except Exception:  # noqa: BLE001 — informational field
        return None


def _log(ctx: Ctx, installer: str, action: str, target: Path, backup, before, after) -> None:
    p = ctx.paths()
    pin_lib.fs("mkdir", p["base"], 0o755)
    pin_lib.fs("mkdir", p["control"], 0o700)
    rec = {"ts": ctx.ts(), "installer": installer, "action": action, "target": str(target),
           "backup": str(backup) if backup else None, "sha_before": _state_sha(before),
           "sha_after": _state_sha(after), "pinned_sha": _pinned_sha(ctx)}
    granted = getattr(ctx, "approval", None)
    if granted:
        rec["approval"] = {"id": granted["id"], "by": granted["by"], "plan_sha": granted["plan_sha"]}
    pin_lib.fs("append", _log_path(ctx), (json.dumps(rec) + "\n").encode("utf-8"))


def read_log(ctx: Ctx) -> list:
    try:
        lines = _log_path(ctx).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    out = []
    for ln in lines:
        try:
            rec = json.loads(ln)
        except ValueError:
            continue
        if isinstance(rec, dict) and rec.get("target"):
            out.append(rec)
    return out


# --------------------------------------------------------------------------- apply

def _confirmed(ctx: Ctx) -> bool:
    mode = getattr(ctx, "mode", "ask")
    if mode == "plan":
        # D147: what was shown so far is the plan; record it and decline, so nothing is written.
        ctx.planned = ctx.shown.getvalue()
        return False
    if mode == "approved":
        got = approval.plan_sha(ctx.label(), ctx.shown.getvalue())
        if got != ctx.approval["plan_sha"]:
            raise RefusedError("the changes differ from the approved plan: preview again")
        return True
    ans = ctx.confirm("Apply? [y/N] ")
    return str(ans or "").strip().lower() in ("y", "yes")


def _apply(ctx: Ctx, targets: list, *, after=None) -> int:
    """targets: [(path, desired_state)]. Diff, confirm, back up, write, log."""
    changes = []
    for path, want in targets:
        cur = _state(path)
        if not _same(cur, want):
            changes.append((path, cur, want))
    if not changes:
        print(f"nothing to do: {ctx.label()} is already installed")
        return 3
    for path, cur, want in changes:
        _print_diff(path, cur, want)
    if not _confirmed(ctx):
        print("not applied")
        return 1
    for path, cur, want in changes:
        bak = _backup(ctx, path, cur)
        _write_state(path, want)
        _log(ctx, ctx.label(), "install", path, bak, cur, want)
        print(f"installed: {path}" + (f" (backup {bak})" if bak else ""))
    if after:
        after()
    return 0


def _label_matches(label: str, ctx: Ctx) -> bool:
    base = f"--install-{ctx.name}"
    if not (label == base or label.startswith(base + "=") or label.startswith(base + " ")):
        return False
    arg = ctx.arg or (ctx.surface if ctx.name == "shims" else None)
    if arg and not label.startswith(f"{base}={arg}"):
        return False
    if ctx.probe and not label.endswith(" --probe"):
        return False
    return True


def _replay(ctx: Ctx) -> tuple:
    """(stacks, order): the per-target install stacks the log replays to. An install pushes, an
    uninstall pops, and a remove-layer (a lower layer taken out from under another installer's layer)
    drops the recorded stack indexes and rebases the entries above them."""
    stacks, order = {}, []
    for rec in read_log(ctx):
        t = rec["target"]
        st = stacks.setdefault(t, [])
        act = rec.get("action")
        if act == "install":
            st.append(rec)
            if _label_matches(rec.get("installer", ""), ctx) and t not in order:
                order.append(t)
        elif act == REMOVE_LAYER:
            idx = [i for i in rec.get("removed_idx") or [] if isinstance(i, int)]
            labels = rec.get("removed_installers") or []
            if not idx or len(idx) != len(labels) or max(idx) >= len(st) or \
                    [st[i].get("installer") for i in idx] != labels:
                continue                     # not the stack it was recorded against: ignore, never guess
            for i in sorted(idx, reverse=True):
                del st[i]
            for i, upd in (rec.get("rebased") or {}).items():
                n = int(i) if str(i).isdecimal() else -1
                if 0 <= n < len(st) and isinstance(upd, dict):
                    st[n] = dict(st[n], **{k: upd[k] for k in ("backup", "sha_after") if k in upd})
        elif st:
            st.pop()
    return stacks, order


def _remove_layer_plan(ctx: Ctx, t: str, st: list, strip) -> tuple:
    """Take this installer's entries out of a target whose top layer belongs to another installer
    (probe hooks installed before the regular shims). Only the entries `strip` identifies are
    removed from the current file; every other entry is kept as is. The layers above are rebased so
    their own later uninstall still rolls back byte for byte, without our entries.

    Returns (path, cur, want, meta, new backup states); meta goes into the remove-layer log record."""
    path = Path(t)
    cur = _state(path)
    idx = [i for i, r in enumerate(st) if _label_matches(r.get("installer", ""), ctx)]
    lo = idx[0]
    want = strip(path, cur)
    kept = [(i, r) for i, r in enumerate(st) if i not in idx]
    new_states = {}                                  # kept entry above lo -> (old backup, new backup)
    for i, r in kept:
        if i < lo:
            continue
        b = Path(r["backup"]) if r.get("backup") else None
        bst = _state(b) if b else None
        if b and bst is None:
            raise InstallerError(f"backup missing: {r['backup']}")
        if i - 1 in idx and _state_sha(bst) == st[i - 1].get("sha_after"):
            # nothing changed between our layer and this install: its backup minus our entries is
            # exactly the state before our lowest contiguous entry (byte for byte, or absent)
            j = i - 1
            while j - 1 in idx:
                j -= 1
            low = st[j].get("backup")
            nst = _state(Path(low)) if low else None
            if low and nst is None:
                raise InstallerError(f"backup missing: {low}")
        else:
            nst = strip(path, bst) if bst is not None else None
        new_states[i] = (bst, nst)
    new_pos = {i: n for n, (i, _r) in enumerate(kept)}
    above = [i for i, _r in kept if i >= lo]
    rebased, new_baks = {}, []
    for k, i in enumerate(above):
        bst, nst = new_states[i]
        upd = {}
        if not _same(bst, nst):
            upd["backup"] = len(new_baks)            # resolved to a written backup path at apply time
            new_baks.append(nst)
        nxt = above[k + 1] if k + 1 < len(above) else None
        if nxt is None:
            if st[i].get("sha_after") == _state_sha(cur):
                upd["sha_after"] = _state_sha(want)
        else:
            nb, nn = new_states[nxt]
            if st[i].get("sha_after") == _state_sha(nb):
                upd["sha_after"] = _state_sha(nn)
        if upd:
            rebased[str(new_pos[i])] = upd
    meta = {"removed_idx": idx, "removed_installers": [st[i].get("installer") for i in idx],
            "rebased": rebased}
    return path, cur, want, meta, new_baks


def _log_remove_layer(ctx: Ctx, label: str, path: Path, backup, before, after, meta: dict) -> None:
    p = ctx.paths()
    pin_lib.fs("mkdir", p["base"], 0o755)
    pin_lib.fs("mkdir", p["control"], 0o700)
    rec = {"ts": ctx.ts(), "installer": label, "action": REMOVE_LAYER, "target": str(path),
           "backup": str(backup) if backup else None, "sha_before": _state_sha(before),
           "sha_after": _state_sha(after), "pinned_sha": _pinned_sha(ctx), **meta}
    pin_lib.fs("append", _log_path(ctx), (json.dumps(rec) + "\n").encode("utf-8"))


def _uninstall(ctx: Ctx, *, extra=(), before=None, after=None, rebase=None, strip=None) -> int:
    """Replay the log per target (install pushes, uninstall pops). The installs of this
    installer on top of a target's stack are undone together: the target returns to the
    backup named by the lowest of them, byte-for-byte, or is removed if that install
    created it. A target whose top install belongs to another installer is refused, unless
    `strip` is given.

    `rebase(path, current, backup)` (H21 only): when the target changed since the install (a host app
    rewrites its own config), undo only this installer's keys on the current file instead of refusing.
    `strip(path, state)` (probe hooks only): when another installer's layer sits on top, remove only
    this installer's entries from the current file and take its layer out of the stack record."""
    stacks, order = _replay(ctx)
    plan, layers = [], []
    for t in order:
        st = stacks[t]
        if not st:
            continue
        if not _label_matches(st[-1].get("installer", ""), ctx):
            if any(_label_matches(r.get("installer", ""), ctx) for r in st):
                if strip is None:
                    raise RefusedError(f"{t} was last changed by {st[-1].get('installer')}; "
                                       "uninstall that first")
                layers.append(_remove_layer_plan(ctx, t, st, strip))
            continue
        run_ = []
        while st and _label_matches(st[-1].get("installer", ""), ctx):
            run_.append(st.pop())
        path = Path(t)
        cur = _state(path)
        low = run_[-1]
        want = None
        if low.get("backup"):
            want = _state(Path(low["backup"]))
            if want is None:
                raise InstallerError(f"backup missing: {low['backup']}")
        if _state_sha(cur) != run_[0].get("sha_after"):
            if rebase is None:
                raise RefusedError(f"foreign edits since install: {t}")
            want = rebase(path, cur, want)
            print(f"note: {t} changed since the install; undoing only the managed entry (keyed), "
                  "not restoring the whole file")
        plan.append((path, cur, want, low.get("backup"), len(run_)))
    for path in extra:
        cur = _state(path)
        if cur is not None and str(path) not in order:
            plan.append((path, cur, None, "__take__", 1))
    if not plan and not layers:
        print(f"nothing to do: no recorded install for {ctx.label()}")
        return 3
    for path, cur, want, _b, _n in plan:
        _print_diff(path, cur, want)
    for path, cur, want, _m, _nb in layers:
        print(f"note: another installer's layer is on top of {path}; removing only this installer's "
              "entries, every other entry stays as it is")
        _print_diff(path, cur, want)
    if not _confirmed(ctx):
        print("not applied")
        return 1
    if before:
        before()
    label = ctx.label().replace("--install-", "--uninstall-", 1)
    for path, cur, want, bak, n in plan:
        if bak == "__take__":
            bak = _backup(ctx, path, cur)
        _write_state(path, want)
        for _ in range(n):
            _log(ctx, label, "uninstall", path, bak, cur, want)
        print(("restored: " if want is not None else "removed: ") + str(path))
    for path, cur, want, meta, new_baks in layers:
        written = [_backup(ctx, path, s) if s is not None else None for s in new_baks]
        for upd in meta["rebased"].values():
            if "backup" in upd:
                w = written[upd["backup"]]
                upd["backup"] = str(w) if w else None
        bak = None
        if not _same(cur, want):
            bak = _backup(ctx, path, cur)
            _write_state(path, want)
        _log_remove_layer(ctx, label, path, bak, cur, want, meta)
        print(f"removed this installer's entries: {path}" + (f" (backup {bak})" if bak else " (none were left)"))
    if after:
        after()
    return 0


# --------------------------------------------------------------------------- sources

def _src(ctx: Ctx, rel: str) -> Path:
    p = ctx.repo / rel
    if not p.is_file():
        raise MissingSource(f"source absent: {rel}")
    return p


def _render_outputs(ctx: Ctx) -> list:
    if ctx.render_list is not None:
        data = ctx.render_list() if callable(ctx.render_list) else ctx.render_list
    else:
        rs = ctx.repo / "00-bootstrap" / "doctor" / "render_shims.py"
        if not rs.is_file():
            raise MissingSource("render_shims.py absent (the output list arrives with H16)")
        try:
            p = subprocess.run([sys.executable, str(rs), "--list", "--json"], capture_output=True,
                               text=True, timeout=RENDER_TIMEOUT)
            data = json.loads(p.stdout) if p.returncode == 0 else None
        except (OSError, subprocess.SubprocessError, ValueError):
            data = None
        if data is None:
            raise MissingSource("render_shims.py --list failed")
    outs = data.get("outputs") if isinstance(data, dict) else data
    return [o for o in outs or [] if isinstance(o, dict)]


def _json_load(path: Path, *, missing=None):
    if not path.exists():
        return missing
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise InstallerError(f"unparseable {path}: {e} (fix by hand; never clobbered)") from e


def _file_state(data: bytes, mode: int):
    return ("file", data, mode)


_SY_BLOCK = re.compile(r"<!-- sy:begin [^\n]*?-->\n.*?<!-- sy:end [^\n]*?-->\n?", re.S)


def keep_sy_blocks(new: bytes, old: bytes | None) -> bytes:
    """`new` with the Synapse blocks in `old` added after it, as `sy setup` places them."""
    if not old:
        return new
    blocks = _SY_BLOCK.findall(old.decode("utf-8", "replace"))
    if not blocks:
        return new
    text = new.decode("utf-8")
    for b in blocks:
        b = b if b.endswith("\n") else b + "\n"
        text = (text if text.endswith("\n") else text + "\n") + "\n" + b
    return text.encode("utf-8")


_SY_HOOK = re.compile(r"(^|/)sy (prime|sessions hook) ")


def _is_sy_hook(entry) -> bool:
    """A hook entry Synapse's `sy setup` wrote (Cursor's flat shape or Codex/Claude's nested one)."""
    if not isinstance(entry, dict):
        return False
    cmds = [entry.get("command")] + [h.get("command") for h in entry.get("hooks") or [] if isinstance(h, dict)]
    return any(isinstance(c, str) and _SY_HOOK.search(c) for c in cmds)


def keep_sy_hooks(new_obj, old: bytes | None):
    """`new_obj` with the Synapse hook entries in `old` kept after its own, event by event."""
    try:
        old_hooks = json.loads(old or b"{}").get("hooks") or {}
    except (ValueError, AttributeError):
        return new_obj
    if not isinstance(old_hooks, dict) or not isinstance(new_obj, dict):
        return new_obj
    for event, entries in old_hooks.items():
        mine = [e for e in entries or [] if _is_sy_hook(e)]
        if mine:
            hooks = new_obj.setdefault("hooks", {})
            hooks[event] = [e for e in hooks.get(event) or [] if e not in mine] + mine
    return new_obj


def _render_target(ctx: Ctx, out: dict, *, keys=None):
    """(install path, desired state) for one render_shims output, or None if tracked."""
    mode = out.get("install_mode")
    dst = ctx.expand(out.get("install_path") or "")
    if mode == "tracked" or dst is None:
        return None
    src = _src(ctx, out.get("path") or "")
    old = _state(dst)
    if mode == "whole-file":
        data = src.read_bytes()
        if src.suffix == ".json":
            obj, changed = merge_settings.expand_home_strings(json.loads(data), ctx.home)
            if old and old[0] == "file" and isinstance(obj, dict):
                kept = keep_sy_hooks(json.loads(json.dumps(obj)), old[1])
                if kept != obj:
                    obj, changed = kept, True
            if changed:
                data = merge_settings.dump(obj).encode("utf-8")
        elif src.suffix == ".md" and old and old[0] == "file":
            data = keep_sy_blocks(data, old[1])
        return dst, _file_state(data, 0o755 if os.access(src, os.X_OK) else 0o644)
    if mode == "claude-settings-keys":
        frag = merge_settings.expand_env_home(json.loads(src.read_text(encoding="utf-8")), ctx.home)
        tgt = _json_load(dst, missing={})
        if not isinstance(tgt, dict):
            raise InstallerError(f"{dst} is not a JSON object (fix by hand)")
        try:
            new = merge_settings.replace_managed(tgt, frag, keys or out.get("keys")
                                                 or out.get("owned_keys") or ["hooks"])
        except ValueError as e:
            raise InstallerError(f"{dst}: {e} (fix by hand)") from e
        return dst, _file_state(merge_settings.dump(new).encode("utf-8"),
                                old[2] if old and old[0] == "file" else 0o600)
    if mode == "merge-hook-entries":
        frag, _ = merge_settings.expand_home_strings(json.loads(src.read_text(encoding="utf-8")),
                                                     ctx.home)
        tgt = _json_load(dst, missing={})
        try:
            new = merge_settings.merge_hook_entries(tgt, frag, retire=out.get("retires") or (),
                                                    home=ctx.home)
        except ValueError as e:
            raise InstallerError(f"{dst}: {e} (fix by hand)") from e
        return dst, _file_state(merge_settings.dump(new).encode("utf-8"),
                                old[2] if old and old[0] == "file" else 0o644)
    if mode == "managed-block":
        block = src.read_text(encoding="utf-8")
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            raise InstallerError(f"{src}: a managed block needs BEGIN and END marker lines")
        begin, end = lines[0], lines[-1]
        cur = old[1].decode("utf-8") if old and old[0] == "file" else ""
        body = block if block.endswith("\n") else block + "\n"
        # Quoted `~/` paths are rendered to this machine's home (codex does not expand `~`).
        home_s = str(ctx.home).replace("\\", "\\\\").replace('"', '\\"')
        body = re.sub(r'(["\'])~/', lambda m: m.group(1) + home_s + "/", body)
        rx = re.compile(re.escape(begin) + r".*?" + re.escape(end) + r"\n?", re.S)
        if dst.suffix == ".toml":
            cur, body = _splice_toml_tables(dst, rx.sub("", cur, count=1), body, begin, end)
            rx = re.compile(r"(?!)")  # the old block is already out of `cur`
        if rx.search(cur):
            new_text = rx.sub(lambda _m: body, cur, count=1)
        else:
            new_text = cur + ("" if not cur or cur.endswith("\n") else "\n") + body
        if dst.suffix == ".toml":
            try:
                import tomllib  # noqa: PLC0415 - optional (python 3.11+)
            except ImportError:
                tomllib = None
            if tomllib is not None:
                try:
                    tomllib.loads(new_text)
                except tomllib.TOMLDecodeError as e:
                    raise InstallerError(f"{dst}: the managed block would make invalid TOML ({e}); a table it "
                                         "declares is already defined outside the block (fix by hand)") from e
        return dst, _file_state(new_text.encode("utf-8"),
                                old[2] if old and old[0] == "file" else 0o644)
    raise InstallerError(f"unknown install_mode {mode!r} for output {out.get('id')}")


SPLICE_TAG = "# snds-workspace"
_TOML_HEADER_RE = re.compile(r"^\s*\[([^\[\]]+)\]\s*(?:#.*)?$")
_TOML_KEY_RE = re.compile(r"^\s*([A-Za-z0-9_.\"'-]+)\s*=")


def _splice_toml_tables(dst: Path, cur: str, body: str, begin: str, end: str) -> tuple:
    """TOML forbids declaring a table twice. When a table the managed block declares already
    exists outside the block (a host app may write one, e.g. Codex's [shell_environment_policy.set]),
    that table's key lines go inside the existing table, each tagged SPLICE_TAG, and the rest stays
    in the block. Lines spliced by an earlier install are removed first, so a reinstall is idempotent;
    uninstall restores the pre-install backup byte for byte. A key the existing table already
    defines is a conflict for the user, never an overwrite. Returns (cur, body)."""
    lines = [ln for ln in cur.splitlines(keepends=True) if not ln.rstrip("\n").endswith(SPLICE_TAG)]
    headers = {}
    for i, ln in enumerate(lines):
        m = _TOML_HEADER_RE.match(ln.rstrip("\n"))
        if m:
            headers.setdefault(m.group(1).strip(), i)
    sections = []                      # block sections: (table, [key lines])
    inner = body.splitlines(keepends=True)
    try:
        b0 = next(i for i, ln in enumerate(inner) if ln.rstrip("\n") == begin)
        b1 = next(i for i, ln in enumerate(inner) if ln.rstrip("\n") == end)
    except StopIteration:
        return "".join(lines), body
    table = None
    for ln in inner[b0 + 1:b1]:
        m = _TOML_HEADER_RE.match(ln.rstrip("\n"))
        if m:
            table = m.group(1).strip()
            sections.append((table, []))
        elif table is not None and ln.strip() and not ln.lstrip().startswith("#"):
            sections[-1][1].append(ln if ln.endswith("\n") else ln + "\n")
    inserts = {}
    for table, keys in sections:
        if table not in headers:
            continue
        start = headers[table] + 1
        stop = next((j for j in range(start, len(lines)) if _TOML_HEADER_RE.match(lines[j].rstrip("\n"))), len(lines))
        existing = {m.group(1): j for j in range(start, stop) for m in [_TOML_KEY_RE.match(lines[j])] if m}
        same = lambda a, b: a.split("#", 1)[0].strip() == b.split("#", 1)[0].strip()
        clash, fresh = [], []
        for ln in keys:
            m = _TOML_KEY_RE.match(ln)
            j = existing.get(m.group(1)) if m else None
            if j is None:
                fresh.append(ln)
            elif same(lines[j], ln):
                # The same key and value already there by hand: adopt that line (tag it) rather than refuse.
                lines[j] = lines[j].rstrip("\n") + "  " + SPLICE_TAG + "\n"
            else:
                clash.append(m.group(1))
        if clash:
            raise InstallerError(f"{dst}: [{table}] already sets {', '.join(sorted(set(clash)))} outside the managed "
                                 "block to a different value; remove it there or rename it, then re-run (fix by hand)")
        inserts[start] = [ln.rstrip("\n") + "  " + SPLICE_TAG + "\n" for ln in fresh]
    if not inserts:
        return "".join(lines), body
    for at in sorted(inserts, reverse=True):
        lines[at:at] = inserts[at]
    spliced = {t for t, _k in sections if t in headers}
    out, skip = [], False
    for ln in inner:
        m = _TOML_HEADER_RE.match(ln.rstrip("\n"))
        if m:
            skip = m.group(1).strip() in spliced
            if skip:
                continue
        elif ln.rstrip("\n") == end:
            skip = False
        if skip and ln.strip():
            continue
        out.append(ln)
    return "".join(lines), "".join(out)


def _script_deps(ctx: Ctx, state) -> list:
    """Hook scripts a rendered registry calls under ~/.claude/hooks (non-HEAL ones)."""
    if not state or state[0] != "file":
        return []
    out = []
    for name in sorted(set(HOOK_SCRIPT_RE.findall(state[1].decode("utf-8", "replace")))):
        if name.startswith("workspace-"):
            continue  # HEAL class: the doctor keeps these current
        src = ctx.repo / "00-bootstrap" / "dist" / name
        if src.is_file():
            out.append((ctx.home / ".claude" / "hooks" / name, _file_state(src.read_bytes(), 0o755)))
    return out


# --------------------------------------------------------------------------- installers

def _pin_is_installed(ctx: Ctx) -> bool:
    p = ctx.paths()
    return p["lib_current"].exists() and os.access(p["bin"] / "ws-hook", os.X_OK)


def _settings_reference_ws_hook(ctx: Ctx) -> bool:
    sj = ctx.home / ".claude" / "settings.json"
    if not sj.exists():
        return False
    try:
        obj = json.loads(sj.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "bin/ws-hook" in sj.read_text(encoding="utf-8", errors="replace")
    blob = json.dumps({"env": obj.get("env"), "hooks": obj.get("hooks")}) if isinstance(obj, dict) else ""
    return "bin/ws-hook" in blob


def do_pin(ctx: Ctx) -> int:
    p = ctx.paths()
    # bin/ws-doctor (W1-6) is the pinned doctor entry SessionStart and launchd run.
    targets = [p["lib_current"], *(p["bin"] / n for n in pin_lib.WRAPPERS), p["root_file"]]
    if ctx.action == "uninstall":
        if _settings_reference_ws_hook(ctx):
            raise RefusedError("~/.claude/settings.json still references bin/ws-hook "
                               "(run --uninstall-claude-overlay first)")
        return _uninstall(ctx)
    sha = ctx.arg or ctx.sha or "HEAD"
    try:
        full = pin_lib._git(ctx.repo, "rev-parse", "--verify", f"{sha}^{{commit}}").strip()
        top = pin_lib._git(ctx.repo, "rev-parse", "--show-toplevel").strip()
    except pin_lib.PinError as e:
        raise MissingSource(str(e)) from e
    want = {p["lib_current"]: ("link", full),
            p["root_file"]: _file_state((top + "\n").encode("utf-8"), 0o644)}
    for name in pin_lib.WRAPPERS:
        try:
            data = pin_lib._git(ctx.repo, "show", f"{full}:00-bootstrap/dist/{name}", text=False)
        except pin_lib.PinError:
            continue
        want[p["bin"] / name] = _file_state(data, 0o755)
    before = {t: _state(t) for t in targets}
    changes = [t for t in want if not _same(before[t], want[t])]
    lib_ready = (p["lib_current"].parent / full / "PIN.json").is_file()
    if not changes and lib_ready:
        print(f"nothing to do: pinned at {full}")
        return 3
    for t in changes:
        _print_diff(t, before[t], want[t])
    if not lib_ready:
        print(f"+ lib/{full}/ (git archive of {len(pin_lib.PINNED_PATHS)} pinned paths, read-only)")
    if not _confirmed(ctx):
        print("not applied")
        return 1
    baks = {t: _backup(ctx, t, before[t]) for t in changes}
    res = pin_lib.pin(full, repo=ctx.repo, home=ctx.home, confirm_real_home=True,
                      agent_check=ctx.agent_check, approved=getattr(ctx, "mode", "ask") == "approved")
    for t in targets:
        after = _state(t)
        if not _same(before[t], after):
            _log(ctx, ctx.label(), "install", t, baks.get(t), before[t], after)
    print(f"pinned {res['sha']} ({len(res['paths'])} paths; absent: {len(res['absent'])})")
    return 0


PROBE_CMD_RE = re.compile(r"(?:^|[/\s])ws-hook\s.*\s--probe(?:\s|$)")


def _is_probe_cmd(cmd, cmds) -> bool:
    return isinstance(cmd, str) and (cmd in cmds or bool(PROBE_CMD_RE.search(cmd)))


def strip_probe_entries(obj, cmds=frozenset()):
    """(new object, removed count): `obj` without the probe hook registrations. A probe entry is one
    whose command is a generated probe command (`cmds`, from the probe fragments) or a pinned ws-hook
    run with --probe. Grouped entries (Claude Code, Codex: {"hooks": [{command}]}) lose only probe
    commands and are dropped when nothing else is left in them; flat entries (Cursor: {command}) are
    dropped. An event list emptied by the removal is dropped too. Everything else is left as is."""
    if not isinstance(obj, dict) or not isinstance(obj.get("hooks"), dict):
        return obj, 0
    out, n = dict(obj), 0
    hooks = {}
    for ev, entries in obj["hooks"].items():
        if not isinstance(entries, list):
            hooks[ev] = entries
            continue
        kept = []
        for e in entries:
            if isinstance(e, dict) and isinstance(e.get("hooks"), list):
                inner = [h for h in e["hooks"] if not (isinstance(h, dict) and _is_probe_cmd(h.get("command"), cmds))]
                if len(inner) != len(e["hooks"]):
                    n += len(e["hooks"]) - len(inner)
                    if not inner:
                        continue
                    e = dict(e, hooks=inner)
                kept.append(e)
            elif isinstance(e, dict) and _is_probe_cmd(e.get("command"), cmds):
                n += 1
            else:
                kept.append(e)
        if kept or not entries:
            hooks[ev] = kept
    out["hooks"] = hooks
    return out, n


def _probe_strip(ctx: Ctx, surface):
    """strip(path, state) for `--uninstall-shims[=S] --probe` under another layer: the file state with
    the probe registrations of the probe outputs that install into `path` removed. The render list
    is read only when a strip is needed (an on-top uninstall never reads it)."""
    cache = {}

    def commands() -> dict:
        if "c" not in cache:
            cache["c"] = _probe_commands(ctx, surface)
        return cache["c"]

    def strip(path: Path, st):
        if st is None:
            return None
        if st[0] != "file":
            raise InstallerError(f"{path} is a symlink; remove the probe entries by hand")
        try:
            obj = json.loads(st[1].decode("utf-8"))
        except ValueError as e:
            raise InstallerError(f"unparseable {path}: {e} (fix by hand; never clobbered)") from e
        new, n = strip_probe_entries(obj, frozenset(commands().get(str(path), ())))
        if n == 0:
            return st
        return _file_state(merge_settings.dump(new).encode("utf-8"), st[2])
    return strip


def _probe_commands(ctx: Ctx, surface) -> dict:
    """{install path: the generated probe commands the probe fragments register there}."""
    cmds_by_path = {}
    for o in _render_outputs(ctx):
        if not o.get("probe") or (surface is not None and o.get("surface") != surface):
            continue
        dst = ctx.expand(o.get("install_path") or "")
        src = ctx.repo / (o.get("path") or "")
        if dst is None or not src.is_file():
            continue
        try:
            frag, _ = merge_settings.expand_home_strings(json.loads(src.read_text(encoding="utf-8")), ctx.home)
        except ValueError:
            continue
        cmds = cmds_by_path.setdefault(str(dst), set())
        for entries in (frag.get("hooks") or {}).values():
            for e in entries if isinstance(entries, list) else []:
                for h in (e.get("hooks") if isinstance(e, dict) and isinstance(e.get("hooks"), list) else [e]):
                    if isinstance(h, dict) and isinstance(h.get("command"), str):
                        cmds.add(h["command"])
    return cmds_by_path


def do_shims(ctx: Ctx) -> int:
    surface = ctx.arg or ctx.surface
    if ctx.action == "uninstall" and ctx.probe:
        # on top: a byte-exact rollback; under another layer (the shims installed after the probe):
        # only the probe entries leave the merged file
        return _uninstall(ctx, strip=_probe_strip(ctx, surface))
    if ctx.action == "uninstall":
        return _uninstall(ctx)      # a pure rollback: every target returns to its pre-install bytes
    outs = [o for o in _render_outputs(ctx)
            if (surface is None or o.get("surface") == surface)
            and bool(o.get("probe")) == ctx.probe and o.get("install_mode") != MCP_MODE]
    targets = []
    for o in outs:
        t = _render_target(ctx, o)
        if t is None:
            continue
        targets.append(t)
        targets += _script_deps(ctx, t[1])
    if targets and surface in (None, "cursor") and not ctx.probe:
        # Wave-0 Cursor scripts the current hooks no longer reference: the install retires them (with a
        # backup, so an uninstall restores them). The doctor's retired-script note points here.
        targets += [(ctx.home / ".claude" / "hooks" / n, None) for n in RETIRED_CURSOR_SCRIPTS
                    if _state(ctx.home / ".claude" / "hooks" / n) is not None]
    if not targets:
        raise MissingSource(f"no installable outputs for surface={surface or 'all'}"
                            f"{' (probe)' if ctx.probe else ''}")
    if not _pin_is_installed(ctx):
        if getattr(ctx, "mode", "ask") != "ask":
            raise RefusedError("the pin isn't installed: install the pin first, then this")
        print("pin missing: installing it first")
        sub = Ctx("pin", None, "install", home=ctx.home, repo=ctx.repo,
                  agent_check=ctx.agent_check, confirm=ctx.confirm, now=ctx.now,
                  which=ctx.which, sha=None, surface=None, probe=False,
                  render_list=ctx.render_list, app_exists=ctx.app_exists)
        rc = do_pin(sub)
        if rc not in (0, 3):
            return rc
    seen, uniq = set(), []
    for path, st in targets:
        if str(path) not in seen:
            seen.add(str(path))
            uniq.append((path, st))
    return _apply(ctx, uniq)


def do_plugin(ctx: Ctx) -> int:
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    targets = []
    for o in _render_outputs(ctx):
        if o.get("layer") != "snds-plugin" or o.get("probe"):
            continue
        t = _render_target(ctx, o)
        if t is None:
            continue
        plugin_dir = t[0].parent.parent
        if not plugin_dir.is_dir():
            raise MissingSource(f"plugin not built at {plugin_dir} "
                                "(run python3 09-tools/build-local-skill-plugin.py first)")
        targets.append(t)
    if not targets:
        raise MissingSource("no snds-plugin output in the render list")
    return _apply(ctx, targets)


def _launchctl(ctx: Ctx, verb: str, plist: Path) -> None:
    """Only for the real home: a temp HOME never reaches launchctl."""
    if not ctx.real or not ctx.which("launchctl"):
        return
    subprocess.run(["launchctl", verb, str(plist)], capture_output=True, timeout=15)


def do_launchd(ctx: Ctx) -> int:
    agents = ctx.home / "Library" / "LaunchAgents"
    plists = [agents / f"{LAUNCHD_LABEL}.plist", agents / f"{REFRESH_LAUNCHD_LABEL}.plist",
              agents / f"{UPKEEP_LAUNCHD_LABEL}.plist"]

    def each(verb, only_present=False):
        for pl in plists:
            if not only_present or pl.exists():
                _launchctl(ctx, verb, pl)
    if ctx.action == "uninstall":
        return _uninstall(ctx, before=lambda: each("unload"), after=lambda: each("load", only_present=True))
    srcs = [_src(ctx, "00-bootstrap/dist/launchd.plist"), _src(ctx, "00-bootstrap/dist/review-refresh.plist"),
            _src(ctx, "00-bootstrap/dist/upkeep.plist")]

    def reload():
        each("unload")
        each("load")
    return _apply(ctx, [(pl, _file_state(src.read_bytes(), 0o644)) for pl, src in zip(plists, srcs)], after=reload)


def do_identity(ctx: Ctx) -> int:
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    rs = ctx.repo / "00-bootstrap" / "doctor" / "render_shims.py"
    if not rs.is_file():
        raise MissingSource("identity emitter absent (arrives with H17)")
    try:
        dev = ctx.pr().current_device().get("id")
    except Exception as e:  # noqa: BLE001
        raise MissingSource(f"device unresolved ({type(e).__name__})") from e
    try:
        p = subprocess.run([sys.executable, str(rs), "--emit", "identity-inc", "--device", str(dev)],
                           capture_output=True, timeout=RENDER_TIMEOUT)
    except (OSError, subprocess.SubprocessError) as e:
        raise MissingSource(f"identity emitter failed ({type(e).__name__})") from e
    if p.returncode != 0 or not p.stdout:
        raise MissingSource("identity emitter not available (arrives with H17)")
    return _apply(ctx, [(ctx.paths()["base"] / "git" / "identity.inc", _file_state(p.stdout, 0o644))])


def _probe_file(ctx: Ctx, surface: str, device: str) -> Path:
    return ctx.repo / PROBES_DIR / f"{surface}@{device}.json"


def _install_known(ctx: Ctx, row) -> bool | None:
    """Whether a surface is installed here, from its install_probe in surfaces.json.

    True or False when the probe gives an answer. None when it cannot: no probe, an item of
    an unknown kind, a relative path, or a check that raised. Callers treat None as
    installed (fail closed).
    """
    probe = row.get("install_probe") if isinstance(row, dict) else None
    items = probe.get("any_of") if isinstance(probe, dict) else None
    if not isinstance(items, list) or not items:
        return None
    unknown = False
    for item in items:
        checked = False
        try:
            cmd = item.get("cmd") if isinstance(item, dict) else None
            if isinstance(cmd, str) and cmd:
                checked = True
                if ctx.which(cmd):
                    return True
            path = item.get("path") if isinstance(item, dict) else None
            if isinstance(path, str) and path:
                full = ctx.expand(path)
                if full is None:
                    unknown = True
                else:
                    checked = True
                    if ctx.app_exists(str(full)):
                        return True
        except Exception:  # noqa: BLE001 - a check that fails gives no answer
            unknown = True
            continue
        if not checked:
            unknown = True
    return None if unknown else False


def overlay_probe_surfaces(ctx: Ctx) -> tuple:
    """(surfaces that need a probe record, refusal reasons) for the Claude overlay.

    The list comes from surfaces.json: every surface in the loaded_by list of the
    claude-user layer that is not in the Claude family and is installed on this device.
    A surface stays in the list when the table has no row for it or its install state
    cannot be determined. A missing or malformed table is a refusal.
    """
    try:
        table = ctx.pr().load_table("surfaces")
    except Exception as e:  # noqa: BLE001
        return [], [f"surfaces table unavailable ({type(e).__name__}); cannot tell which "
                    "hosts load the Claude overlay"]
    if not isinstance(table, dict):
        return [], ["surfaces table is not an object; cannot tell which hosts load the Claude overlay"]
    layer = next((ly for ly in table.get("layers") or []
                  if isinstance(ly, dict) and ly.get("id") == OVERLAY_LAYER_ID), None)
    loaded_by = layer.get("loaded_by") if layer else None
    if not isinstance(loaded_by, list):
        return [], [f"surfaces table has no {OVERLAY_LAYER_ID} layer with a loaded_by list; "
                    "cannot tell which hosts load the Claude overlay"]
    rows = {r.get("id"): r for r in table.get("surfaces") or [] if isinstance(r, dict)}
    needed, reasons = [], []
    for sid in loaded_by:
        if not isinstance(sid, str) or not SURFACE_ID_RE.match(sid):
            reasons.append(f"surfaces table: {OVERLAY_LAYER_ID} loaded_by has an invalid surface id "
                           f"{sid!r}")
            continue
        if sid in needed:
            continue
        row = rows.get(sid)
        if row is not None and row.get("family") == CLAUDE_FAMILY:
            continue
        if row is not None and _install_known(ctx, row) is False:
            continue
        needed.append(sid)
    return needed, reasons


def _git_floor_refusals(ctx: Ctx, dev: str) -> list:
    """The floor is a config-based git hook; git older than 2.54 ignores `hook.*` config silently,
    so the overlay would install with no floor and no error. Require this device's git record
    (profile_resolve.py gitcaps --record) to show config_hooks true."""
    f = _probe_file(ctx, "git", dev)
    if not f.is_file():
        return [f"git capability record missing: {PROBES_DIR}/git@{dev}.json "
                "(run python3 09-tools/profile_resolve.py gitcaps --record)"]
    try:
        rec = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [f"git capability record unreadable: git@{dev}"]
    if not isinstance(rec, dict) or rec.get("config_hooks") is not True:
        ver = rec.get("git_version") if isinstance(rec, dict) else None
        return [f"git@{dev} shows no config-based hooks (git {ver or 'unknown'}; the floor needs git >= 2.54 "
                "on PATH, then re-record gitcaps)"]
    return []


def overlay_refusals(ctx: Ctx) -> list:
    reasons = []
    p = ctx.paths()
    if not os.access(p["bin"] / "ws-hook", os.X_OK):
        reasons.append("bin/ws-hook missing or not executable (run --install-pin)")
    if not p["lib_current"].exists():
        reasons.append("lib/current missing (run --install-pin)")
    elif not _pin_has_env_file(p["lib_current"]):
        # D-W1-4: the settings fragment is hooks-only now; a pin older than the env-file step would
        # leave a fresh device's Claude shells with no overlay at all.
        reasons.append("the pinned ws-hook predates the env-file step (run --install-pin first)")
    try:
        dev = ctx.pr().current_device().get("id") or "unknown"
    except Exception as e:  # noqa: BLE001
        dev = "unknown"
        reasons.append(f"device unresolved ({type(e).__name__})")
    reasons += _git_floor_refusals(ctx, dev)
    needed, table_reasons = overlay_probe_surfaces(ctx)
    reasons += table_reasons
    claude_env = _claude_settings_env_names(ctx)
    for s in needed:
        f = _probe_file(ctx, s, dev)
        if not f.is_file():
            reasons.append(f"probe record missing: {PROBES_DIR}/{s}@{dev}.json")
            continue
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            reasons.append(f"probe record unreadable: {s}@{dev}")
            continue
        # Every env probe the record keeps (one per `via`), plus the legacy single `env_probe`.
        envps = []
        if isinstance(rec, dict):
            envps = [e for e in [rec.get("env_probe"), *(rec.get("env_probes") or {}).values()] if isinstance(e, dict)]
        if any((e.get("env_presence") or {}).get("WS_CLAUDE_OVERLAY") is True for e in envps):
            reasons.append(f"probe {s}@{dev} shows env import of the Claude overlay "
                           "(WS_CLAUDE_OVERLAY present)")
            continue
        # Another host that imports Claude's settings env gets whatever overlay names are in it. The
        # env-file channel (D-W1-4) puts none there, so only a leaked overlay name refuses; other names
        # from Claude's settings env in that shell (the Personal MBP shape) are not the overlay.
        names = set().union(*[set(e.get("env_marker_names") or []) for e in envps]) if envps else set()
        leaked = sorted(n for n in names & claude_env if is_overlay_env_name(n))
        if leaked:
            reasons.append(f"probe {s}@{dev} shows env import of Claude settings env ({', '.join(leaked)}); "
                           "the overlay in the settings env reaches that host (retire it after the env-file "
                           "channel is live: --install-claude-overlay-retire-env)")
    reasons += channel_leak_refusals(ctx, dev)
    return reasons


def is_overlay_env_name(name) -> bool:
    return isinstance(name, str) and (name in OVERLAY_ENV_MARKERS or bool(OVERLAY_GIT_CONFIG_RE.match(name)))


def _env_views(rec) -> list:
    """Every env view a probe record keeps: env_probe, env_probes (one per via), hook-probe events."""
    if not isinstance(rec, dict):
        return []
    views = [rec.get("env_probe"), *((rec.get("env_probes") or {}).values())]
    hp = rec.get("hook_probe")
    if isinstance(hp, dict):
        views += list((hp.get("events") or {}).values())
    return [v for v in views if isinstance(v, dict)]


def _shows_channel(view: dict) -> bool:
    return ((view.get("env_presence") or {}).get(OVERLAY_CHANNEL_NAME) is True
            or OVERLAY_CHANNEL_NAME in (view.get("env_marker_names") or []))


def _surface_rows(ctx: Ctx) -> dict:
    try:
        table = ctx.pr().load_table("surfaces")
    except Exception:  # noqa: BLE001 - overlay_probe_surfaces already refuses on a missing table
        return {}
    rows = table.get("surfaces") if isinstance(table, dict) else None
    return {r.get("id"): r for r in rows or [] if isinstance(r, dict)}


def channel_leak_refusals(ctx: Ctx, dev: str) -> list:
    """WS_OVERLAY_CHANNEL is set only by the Claude env-file channel. Any non-Claude probe record of
    this device that shows it means the channel reached another host: refuse."""
    rows = _surface_rows(ctx)
    reasons = []
    suffix = f"@{dev}.json"
    for f in sorted((ctx.repo / PROBES_DIR).glob(f"*{suffix}")):
        sid = f.name[:-len(suffix)]
        if (rows.get(sid) or {}).get("family") == CLAUDE_FAMILY:
            continue
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            reasons.append(f"probe record unreadable: {sid}@{dev}")
            continue
        if any(_shows_channel(v) for v in _env_views(rec)):
            reasons.append(f"probe {sid}@{dev} shows {OVERLAY_CHANNEL_NAME}: the Claude env-file overlay "
                           "reached a non-Claude shell")
    return reasons


def _pin_has_env_file(lib: Path) -> bool:
    try:
        return "def env_file(" in (lib / "09-tools" / "ws_hook.py").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False


def _claude_settings_env_names(ctx: Ctx) -> set:
    """Env names Claude Code applies from settings: the user layer and this repo's project layer."""
    names: set = set()
    for f in (ctx.home / ".claude" / "settings.json", ctx.repo / ".claude" / "settings.json"):
        try:
            env = json.loads(f.read_text(encoding="utf-8")).get("env") or {}
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(env, dict):
            names |= {k for k in env if isinstance(k, str)}
    return names


# Until 2026-10-06 the overlay included a blank-identity file here (claude-employer-noident.inc); it is now
# rendered as dist/git/claude-employer-identity.inc and installed with the rest of dist/git
# (decision-claude-employer-surface). The old file, if present, is no longer referenced.
EMPLOYER_INC_NAME = "claude-employer-identity.inc"


def _permission_rules(ctx: Ctx) -> dict:
    """H15: the Claude deny/ask rules for employer checkouts and employer vault folders, rendered for
    this device by render_shims.py (the rules name paths, so they are rendered per device, never tracked)."""
    rs = ctx.repo / "00-bootstrap" / "doctor" / "render_shims.py"
    if not rs.is_file():
        raise MissingSource("render_shims.py absent")
    dev = ctx.pr().current_device()["id"]
    try:
        p = subprocess.run([sys.executable, str(rs), "--emit", "claude-permissions", "--device", dev],
                           capture_output=True, text=True, timeout=RENDER_TIMEOUT,
                           env=dict(os.environ, HOME=str(ctx.home)))
        data = json.loads(p.stdout) if p.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError):
        data = None
    rules = (data or {}).get("permissions")
    if not isinstance(rules, dict):
        raise MissingSource("render_shims.py --emit claude-permissions failed")
    return rules


def do_claude_permissions(ctx: Ctx) -> int:
    """Merge the rendered deny/ask rules into ~/.claude/settings.json `permissions`, keeping every
    existing rule; uninstall restores the pre-install backup byte for byte."""
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    rules = _permission_rules(ctx)
    dst = ctx.home / ".claude" / "settings.json"
    tgt = _json_load(dst, missing={})
    if not isinstance(tgt, dict):
        raise InstallerError(f"{dst} is not a JSON object (fix by hand)")
    perms = dict(tgt.get("permissions") or {})
    for key in ("deny", "ask"):
        cur = list(perms.get(key) or [])
        perms[key] = cur + [r for r in rules.get(key) or [] if r not in cur]
    old = _state(dst)
    return _apply(ctx, [(dst, _file_state(merge_settings.dump(dict(tgt, permissions=perms)).encode("utf-8"),
                                          old[2] if old and old[0] == "file" else 0o600))])


def do_claude_overlay(ctx: Ctx) -> int:
    """D-W1-4: the env file, the hooks-only settings keys and the git and gh files. The settings `env`
    is never touched here (install the new channel first; claude-overlay-retire-env removes the old)."""
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    reasons = overlay_refusals(ctx)
    if reasons:
        raise RefusedError("; ".join(reasons))
    outs = {o.get("id"): o for o in _render_outputs(ctx)}
    for oid in (OVERLAY_OUTPUT_ID, OVERLAY_ENV_OUTPUT_ID):
        if oid not in outs:
            raise MissingSource(f"render list has no {oid} output")
    out = dict(outs[OVERLAY_OUTPUT_ID])
    out["install_mode"] = "claude-settings-keys"
    targets = [_render_target(ctx, out, keys=["hooks"])]
    base = ctx.paths()["base"]
    envf = _src(ctx, outs[OVERLAY_ENV_OUTPUT_ID].get("path") or "")
    targets.append((base / OVERLAY_ENV_FILE, _file_state(envf.read_bytes(), 0o644)))
    for sub, mode in (("git", 0o644), ("gh-claude", 0o600)):
        d = ctx.repo / "00-bootstrap" / "dist" / sub
        if d.is_dir():
            for f in sorted(d.iterdir()):
                if f.is_file():
                    targets.append((base / sub / f.name, _file_state(f.read_bytes(), mode)))
    if not any(tgt.name == EMPLOYER_INC_NAME for tgt, _st in targets):
        raise MissingSource(f"dist/git/{EMPLOYER_INC_NAME} absent (run render_shims.py --write)")
    return _apply(ctx, targets)


def _settings_hooks_text(obj) -> str:
    return json.dumps(obj.get("hooks")) if isinstance(obj, dict) else ""


def retire_env_refusals(ctx: Ctx, settings) -> list:
    """The old channel goes only after the new one is proven on this device: the env file installed, its
    SessionStart entry registered, and a live Claude-shell probe that shows WS_OVERLAY_CHANNEL."""
    reasons = []
    if not (ctx.paths()["base"] / OVERLAY_ENV_FILE).is_file():
        reasons.append(f"~/.config/snds-workspace/{OVERLAY_ENV_FILE} not installed (run --install-claude-overlay)")
    if ENV_FILE_HOOK not in _settings_hooks_text(settings):
        reasons.append("~/.claude/settings.json has no `ws-hook env-file` SessionStart entry "
                       "(run --install-claude-overlay)")
    try:
        dev = ctx.pr().current_device().get("id") or "unknown"
    except Exception as e:  # noqa: BLE001
        return reasons + [f"device unresolved ({type(e).__name__})"]
    f = _probe_file(ctx, "claude-code", dev)
    try:
        rec = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        rec = None
    envps = []
    if isinstance(rec, dict):
        envps = [e for e in [rec.get("env_probe"), *(rec.get("env_probes") or {}).values()] if isinstance(e, dict)]
    if not any(_shows_channel(e) for e in envps):
        reasons.append(f"{PROBES_DIR}/claude-code@{dev}.json has no env probe with {OVERLAY_CHANNEL_NAME}: from a "
                       "new Claude session's shell, run python3 09-tools/ws_hook.py probe-env --host claude-code "
                       "--record, then commit the record")
    return reasons


def do_claude_overlay_retire_env(ctx: Ctx) -> int:
    """Remove only the overlay's env names from ~/.claude/settings.json (every other env name and
    settings key stays). Uninstall restores the pre-retire bytes."""
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    dst = ctx.home / ".claude" / "settings.json"
    tgt = _json_load(dst, missing=None)
    if tgt is None:
        raise MissingSource(f"{dst} absent")
    if not isinstance(tgt, dict):
        raise InstallerError(f"{dst} is not a JSON object (fix by hand)")
    reasons = retire_env_refusals(ctx, tgt)
    if reasons:
        raise RefusedError("; ".join(reasons))
    env = tgt.get("env")
    if not isinstance(env, dict) or not any(is_overlay_env_name(k) for k in env):
        print(f"nothing to do: no overlay env names in {dst}")
        return 3
    new = dict(tgt)
    kept = {k: v for k, v in env.items() if not is_overlay_env_name(k)}
    if kept:
        new["env"] = kept
    else:
        new.pop("env")
    old = _state(dst)
    return _apply(ctx, [(dst, _file_state(merge_settings.dump(new).encode("utf-8"), old[2]))])


def do_sandbox_roots(ctx: Ctx) -> int:
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    try:
        table = ctx.pr().load_table("surfaces")
    except Exception as e:  # noqa: BLE001
        raise MissingSource(f"surfaces table unavailable ({type(e).__name__})") from e
    rows = [r for r in (table.get("surfaces") or []) if isinstance(r, dict) and r.get("sandbox")]
    if not rows:
        raise MissingSource("no surface declares a sandbox")
    tel = ctx.paths()["telemetry"]
    targets = []
    for r in rows:
        sb = r["sandbox"]
        key = sb.get("write_root_key") or "write roots"
        cfg = ctx.expand(sb.get("config_path") or "")
        if cfg is None or sb.get("config_path_verified") is not True:
            print(f"{r.get('id')}: sandbox config path unverified; nothing installed. By hand, "
                  f"add {tel} to `{key}` in that host's sandbox settings.")
            continue
        frag_outs = [o for o in _render_outputs(ctx)
                     if o.get("surface") == r.get("id") and "sandbox" in str(o.get("id"))]
        if not frag_outs:
            continue
        frag, _ = merge_settings.expand_home_strings(
            json.loads(_src(ctx, frag_outs[0].get("path") or "").read_text(encoding="utf-8")),
            ctx.home)
        tgt = _json_load(cfg, missing={})
        new = merge_settings.merge(json.loads(json.dumps(tgt)), frag)
        old = _state(cfg)
        targets.append((cfg, _file_state(merge_settings.dump(new).encode("utf-8"),
                                         old[2] if old and old[0] == "file" else 0o644)))
    if not targets:
        return 3
    return _apply(ctx, targets)


PROJECTS_POINTER_SRC = "00-bootstrap/dist/projects-AGENTS.md"


def do_projects_pointer(ctx: Ctx) -> int:
    """H6: the machine-local ~/Projects/AGENTS.md pointer (rendered by render_shims.py from
    beacons.json; each family's rule plus the neutral `ws` commands). Whole file, never merged."""
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    src = _src(ctx, PROJECTS_POINTER_SRC)
    return _apply(ctx, [(ctx.home / "Projects" / "AGENTS.md", _file_state(src.read_bytes(), 0o644))])


HOME_BEACON_SRC = "00-bootstrap/dist/user-CLAUDE.md"


def do_home_beacon(ctx: Ctx) -> int:
    """The home AGENTS.md Cursor walks to from any folder under $HOME. Same bytes as the Claude
    user beacon (beacons.json, claude variant). Whole file, never merged. Employer repos do not
    receive a copy."""
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    src = _src(ctx, HOME_BEACON_SRC)
    return _apply(ctx, [(ctx.home / "AGENTS.md", _file_state(src.read_bytes(), 0o644))])


USER_SKILLS_BUILDER = "09-tools/build-local-skill-plugin.py"
USER_SKILLS_DIR = ".agents/skills"                 # under HOME: read by Codex and Cursor from any cwd
USER_SKILLS_MARKER = "<!-- generated by 09-tools/build-local-skill-plugin.py"


def do_user_skills(ctx: Ctx) -> int:
    """H20: user-level pointer wrappers for the workspace workflows (~/.agents/skills/<name>/SKILL.md,
    absolute Canonical paths into this checkout), rendered by the builder's --user mode into a temp
    dir and applied here. A same-named skill Sean wrote by hand (no generated marker) refuses."""
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    builder = _src(ctx, USER_SKILLS_BUILDER)
    root = ctx.repo.resolve()
    with tempfile.TemporaryDirectory(prefix="ws-user-skills-") as td:
        try:
            r = subprocess.run([sys.executable, str(builder), "--user", "--out", td, "--root", str(root), "--json"],
                               capture_output=True, text=True, timeout=RENDER_TIMEOUT)
        except (OSError, subprocess.SubprocessError) as e:
            raise MissingSource(f"{USER_SKILLS_BUILDER} --user failed ({type(e).__name__})") from e
        if r.returncode != 0:
            raise MissingSource(f"{USER_SKILLS_BUILDER} --user exited {r.returncode}: {r.stderr.strip()[:200]}")
        dest = ctx.home / USER_SKILLS_DIR
        targets, clash = [], []
        for f in sorted(Path(td).glob("*/SKILL.md")):
            dst = dest / f.parent.name / "SKILL.md"
            try:
                cur = dst.read_text(encoding="utf-8") if dst.is_file() and not dst.is_symlink() else None
            except (OSError, UnicodeDecodeError):
                cur = ""
            if dst.is_symlink() or (cur is not None and USER_SKILLS_MARKER not in cur):
                clash.append(str(dst))
            targets.append((dst, _file_state(f.read_bytes(), 0o644)))
    if not targets:
        raise MissingSource(f"{USER_SKILLS_BUILDER} --user wrote no wrappers")
    if clash:
        raise RefusedError("not generated by the workspace (move them aside first): " + ", ".join(clash))
    return _apply(ctx, targets)


def do_no_source(ctx: Ctx) -> int:
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    raise MissingSource(f"{ctx.name}: no wave-0 source")


# H18: the global git lanes. One rendered include under ~/.config/snds-workspace and one managed
# include block in ~/.gitconfig; the lanes exec the PINNED git_lanes.py. Constants mirror
# 09-tools/git_lanes.py (the self-test asserts they agree).
GIT_LANES_DIST = "00-bootstrap/dist/git/lanes/ws-lanes.inc"
GIT_LANES_INC = ".config/snds-workspace/git/lanes/ws-lanes.inc"          # under HOME
GIT_LANES_PINNED = "09-tools/git_lanes.py"                               # under lib/current
GH_ROUTE_WRAPPERS = ("gh", "git-credential-ws")                          # pin_lib.WRAPPERS, in bin/
GH_ROUTE_LINK = ".local/bin/gh"                                             # under HOME; first on PATH
GIT_LANES_BEGIN = "# BEGIN snds-workspace git lanes (installers.py git-hooks; do not edit)"
GIT_LANES_END = "# END snds-workspace git lanes"
GIT_WS_HOOK = "09-tools/ws_hook.py"                                      # the lanes' pinned entry (W2-0 #2)
# H11: `--install-git-hooks=block` adds `[ws] pushgate = block` to the managed block (this machine holds a
# push on a red pre-push verify); `--install-git-hooks` (or `=report`) writes the block without it.
PUSHGATE_MODES = ("report", "block")


def _in_git_repo(path: Path):
    """The work tree (or git dir) containing `path`, or None: a lane include must never live in a
    repo, where a commit, checkout or agent edit could change what every repo on the device runs."""
    cur = path.parent
    for _ in range(64):
        try:
            if (cur / ".git").exists() or (cur / "HEAD").is_file() and (cur / "objects").is_dir():
                return cur
        except OSError:
            return None
        if cur.parent == cur:
            return None
        cur = cur.parent
    return None


def git_hooks_refusals(ctx: Ctx) -> list:
    reasons = []
    p = ctx.paths()
    if not (p["lib_current"] / GIT_LANES_PINNED).is_file():
        reasons.append(f"the pinned lib has no {GIT_LANES_PINNED} (it must be in pin_lib.PINNED_PATHS; "
                       "then run workspace-doctor.sh --install-pin), so the lanes would silently allow everything")
    if not (p["lib_current"] / GIT_WS_HOOK).is_file() or not os.access(p["bin"] / "ws-hook", os.X_OK):
        reasons.append(f"the lanes enter through bin/ws-hook and the pinned {GIT_WS_HOOK}; one is missing (run "
                       "workspace-doctor.sh --install-pin), so the lanes would silently allow everything")
    try:
        dev = ctx.pr().current_device().get("id") or "unknown"
    except Exception as e:  # noqa: BLE001
        dev = "unknown"
        reasons.append(f"device unresolved ({type(e).__name__})")
    reasons += [r.replace("the floor needs", "the git lanes need") for r in _git_floor_refusals(ctx, dev)]
    inc = ctx.home / GIT_LANES_INC
    repo = _in_git_repo(inc)
    if repo is not None:
        reasons.append(f"the lane include {inc} would lie inside the git repository {repo}")
    gc = ctx.home / ".gitconfig"
    if os.path.islink(gc):
        reasons.append(f"{gc} is a symlink (a dotfiles checkout?); the installer never rewrites a link — add "
                       f"the include block from {GIT_LANES_DIST}'s header by hand, or replace the link with a file")
    if os.environ.get("GIT_CONFIG_GLOBAL") and ctx.real:
        reasons.append("GIT_CONFIG_GLOBAL is set in this shell, so git would not read ~/.gitconfig; unset it first")
    # the GitHub route (2026-10-13): the lanes include names bin/git-credential-ws, and every surface's gh
    # reaches bin/gh through a ~/.local/bin link (first on PATH on both Macs)
    for name in GH_ROUTE_WRAPPERS:
        if not os.access(p["bin"] / name, os.X_OK):
            reasons.append(f"bin/{name} is missing (run workspace-doctor.sh --install-pin first), so GitHub logins "
                           "would have no route")
    link = ctx.home / GH_ROUTE_LINK
    want = str(p["bin"] / "gh")
    if (os.path.islink(link) and os.readlink(link) != want) or (link.exists() and not os.path.islink(link)):
        reasons.append(f"{link} already exists and is not the workspace gh route; move it aside first")
    return reasons


def gitconfig_with_lanes(cur: str, home: Path, pushgate: str = "report") -> str:
    hold = "[ws]\n\tpushgate = block\n" if pushgate == "block" else ""
    block = f"{GIT_LANES_BEGIN}\n[include]\n\tpath = ~/{GIT_LANES_INC}\n{hold}{GIT_LANES_END}\n"
    rx = re.compile(re.escape(GIT_LANES_BEGIN) + r".*?" + re.escape(GIT_LANES_END) + r"\n?", re.S)
    if rx.search(cur):
        return rx.sub(lambda _m: block, cur, count=1)
    return cur + ("" if not cur or cur.endswith("\n") else "\n") + block


def do_git_hooks(ctx: Ctx) -> int:
    """--install-git-hooks: the include file plus one managed include block in ~/.gitconfig.
    Refuses unless the pinned lib carries git_lanes.py and this device's git record shows config
    hooks (git >= 2.54). Uninstall restores ~/.gitconfig byte-for-byte (or removes it if the
    installer created it) and removes the include. `git-hooks=block` (H11) also sets `ws.pushgate = block`
    inside the managed block: this machine then holds a push whose pre-push verify is red."""
    if ctx.action == "uninstall":
        return _uninstall(ctx)
    src = _src(ctx, GIT_LANES_DIST)
    reasons = git_hooks_refusals(ctx)
    if reasons:
        raise RefusedError("; ".join(reasons))
    inc = ctx.home / GIT_LANES_INC
    gc = ctx.home / ".gitconfig"
    old = _state(gc)
    try:
        cur = old[1].decode("utf-8") if old else ""
    except UnicodeDecodeError as e:
        raise InstallerError(f"{gc} is not UTF-8 (fix by hand)") from e
    new = gitconfig_with_lanes(cur, ctx.home, ctx.arg or "report")
    return _apply(ctx, [(inc, _file_state(src.read_bytes(), 0o644)),
                        (gc, _file_state(new.encode("utf-8"), old[2] if old else 0o644)),
                        (ctx.home / GH_ROUTE_LINK, ("link", str(ctx.paths()["bin"] / "gh")))])


# --------------------------------------------------------------------------- H21 workspace MCP

_MCP_HEADER_RE = re.compile(r'^\s*\[\s*mcp_servers\.(?:"([^"]+)"|([A-Za-z0-9_-]+))(\.[^\]]*)?\s*\]\s*(?:#.*)?$')
_ANY_HEADER_RE = re.compile(r"^\s*\[")


def _mcp_json_dump(obj) -> bytes:
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def _mcp_entry(ctx: Ctx, out: dict) -> tuple:
    """(server key, the rendered entry text with {vault} and python3 resolved for this machine)."""
    src = _src(ctx, out.get("path") or "").read_text(encoding="utf-8")
    vault = str(ctx.repo.resolve())
    # The entry is started by an app with its own PATH, so it needs a full path that stays put.
    # The first python3 on a person's PATH is often a package manager's link, which goes away
    # when that package changes (2026-11: Homebrew dropped /opt/homebrew/bin/python3 and both
    # registrations on the Personal MBP stopped starting). Prefer the system one when it exists.
    py = STABLE_PYTHON if os.access(STABLE_PYTHON, os.X_OK) else (ctx.which("python3") or "python3")
    text = src.replace("{vault}", vault.replace("\\", "\\\\").replace('"', '\\"'))
    text = text.replace('"command": "python3"', f'"command": {json.dumps(py)}')
    text = text.replace('command = "python3"', f"command = {json.dumps(py)}")
    return str(out.get("server")), text


def _mcp_json_swap(servers: dict, key: str, entry, drop: list) -> dict:
    """servers with `drop` names and any old `key` removed and `key` placed where the first of them was."""
    out, placed = {}, False
    for name, val in servers.items():
        if name == key or name in drop:
            if not placed:
                out[key], placed = entry, True
            continue
        out[name] = val
    if not placed:
        out[key] = entry
    return out


def _toml_tables(lines: list, names: set) -> list:
    """[(start, stop)] line spans of the [mcp_servers.<name>] tables (and their subtables) for names."""
    spans, i = [], 0
    while i < len(lines):
        m = _MCP_HEADER_RE.match(lines[i].rstrip("\n"))
        if m and (m.group(1) or m.group(2)) in names:
            name, j = m.group(1) or m.group(2), i + 1
            while j < len(lines):
                h = lines[j].rstrip("\n")
                if _ANY_HEADER_RE.match(h) or h.startswith("# BEGIN ") or h.startswith("# END "):
                    m2 = _MCP_HEADER_RE.match(h)
                    if not (m2 and (m2.group(1) or m2.group(2)) == name and m2.group(3)):
                        break
                j += 1
            spans.append((i, j))
            i = j
            continue
        i += 1
    return spans


def _toml_check(dst: Path, text: str) -> None:
    try:
        import tomllib  # noqa: PLC0415 - optional (python 3.11+)
    except ImportError:
        return
    try:
        tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        raise InstallerError(f"{dst}: the MCP block would make invalid TOML ({e}) (fix by hand)") from e


def _mcp_block_span(lines: list, begin: str, end: str):
    try:
        b = next(i for i, ln in enumerate(lines) if ln.rstrip("\n") == begin)
        e = next(i for i, ln in enumerate(lines) if i > b and ln.rstrip("\n") == end)
        return b, e + 1
    except StopIteration:
        return None


def _mcp_install_state(ctx: Ctx, out: dict, dst: Path):
    key, text = _mcp_entry(ctx, out)
    drop = [str(x) for x in out.get("replaces") or []]
    old = _state(dst)
    if old is not None and old[0] != "file":
        raise InstallerError(f"{dst} is a symlink; refusing to rewrite it (fix by hand)")
    mode = old[2] if old else (0o600 if dst.name == ".claude.json" else 0o644)
    if dst.suffix == ".toml":
        body = text if text.endswith("\n") else text + "\n"
        blines = [ln for ln in body.splitlines() if ln.strip()]
        begin, end = blines[0], blines[-1]
        lines = old[1].decode("utf-8").splitlines(True) if old else []
        span = _mcp_block_span(lines, begin, end)
        at = None
        if span:
            at = span[0]
            del lines[span[0]:span[1]]
        if _toml_tables(lines, {key}):
            raise InstallerError(f"{dst}: [mcp_servers.{key}] already exists outside the managed block (fix by hand)")
        for a, b in reversed(_toml_tables(lines, set(drop))):
            del lines[a:b]
            at = a if at is None or a < at else at
        if at is None:
            if lines and not lines[-1].endswith("\n"):
                lines[-1] += "\n"
            if lines and lines[-1].strip():
                lines.append("\n")
            at = len(lines)
        lines[at:at] = [body] + (["\n"] if at < len(lines) and lines[at].strip() else [])
        new = "".join(lines)
        _toml_check(dst, new)
        return _file_state(new.encode("utf-8"), mode)
    obj = _json_load(dst, missing={})
    if not isinstance(obj, dict) or not isinstance(obj.get("mcpServers", {}), dict):
        raise InstallerError(f"{dst}: not a JSON object with an mcpServers object (fix by hand)")
    entry = json.loads(text)["mcpServers"][key]
    obj["mcpServers"] = _mcp_json_swap(dict(obj.get("mcpServers") or {}), key, entry, drop)
    return _file_state(_mcp_json_dump(obj), mode)


def _mcp_rebase(ctx: Ctx, out: dict):
    """Keyed undo for a host-rewritten config: drop our entry, put back the replaced entries the
    pre-install backup held (their exact values; for TOML their exact lines)."""
    key = str(out.get("server"))
    drop = [str(x) for x in out.get("replaces") or []]

    def rebase(path: Path, cur, backup):
        if cur is None or cur[0] != "file":
            return backup
        if path.suffix == ".toml":
            _k, text = _mcp_entry(ctx, out)
            blines = [ln for ln in text.splitlines() if ln.strip()]
            lines = cur[1].decode("utf-8").splitlines(True)
            span = _mcp_block_span(lines, blines[0], blines[-1])
            at = len(lines)
            if span:
                at = span[0]
                del lines[span[0]:span[1]]
            present = {n for n in drop if _toml_tables(lines, {n})}
            if backup is not None and backup[0] == "file":
                blines_b = backup[1].decode("utf-8").splitlines(True)
                for a, b in _toml_tables(blines_b, set(drop) - present):
                    chunk = blines_b[a:b]
                    lines[at:at] = chunk
                    at += len(chunk)
            new = "".join(lines)
            _toml_check(path, new)
            return _file_state(new.encode("utf-8"), cur[2])
        try:
            obj = json.loads(cur[1].decode("utf-8"))
        except ValueError as e:
            raise InstallerError(f"unparseable {path}: {e} (fix by hand; never clobbered)") from e
        servers = dict(obj.get("mcpServers") or {}) if isinstance(obj, dict) else {}
        old = {}
        if backup is not None and backup[0] == "file":
            try:
                old = dict((json.loads(backup[1].decode("utf-8")) or {}).get("mcpServers") or {})
            except ValueError:
                old = {}
        restored, out_s, placed = {n: old[n] for n in drop if n in old and n not in servers}, {}, False
        for name, val in servers.items():
            if name == key:
                out_s.update(restored)
                placed = True
                continue
            out_s[name] = val
        if not placed:
            out_s.update(restored)
        if out_s or "mcpServers" in (json.loads(backup[1].decode("utf-8")) if backup else {}):
            obj["mcpServers"] = out_s
        else:
            obj.pop("mcpServers", None)
        if backup is None and obj == {}:
            return None
        return _file_state(_mcp_json_dump(obj), cur[2])
    return rebase


def do_mcp(ctx: Ctx) -> int:
    """H21: --install-mcp=HOST puts the workspace MCP server (09-tools/workspace_mcp.py in this checkout)
    in HOST's MCP config in place of workspace-fs. Uninstall restores the pre-install file byte for byte,
    or, when the host app rewrote the file since, only the replaced entry (keyed)."""
    host = ctx.arg
    if host not in MCP_HOSTS:
        raise InstallerError(f"name a host: --install-mcp=<{'|'.join(MCP_HOSTS)}>")
    outs = [o for o in _render_outputs(ctx) if o.get("install_mode") == MCP_MODE and o.get("surface") == host]
    if not outs:
        raise MissingSource(f"no MCP registration output for {host} in the render list")
    out = outs[0]
    if ctx.action == "uninstall":
        return _uninstall(ctx, rebase=_mcp_rebase(ctx, out))
    dst = ctx.expand(out.get("install_path") or "")
    if dst is None:
        raise MissingSource(f"{out.get('id')}: no install_path")
    if not dst.parent.is_dir() or (host == "claude-code" and not dst.exists()):
        raise MissingSource(f"{host} is not set up on this machine ({dst} absent)")
    return _apply(ctx, [(dst, _mcp_install_state(ctx, out, dst))])


HANDLERS = {
    "pin": do_pin, "shims": do_shims, "git-hooks": do_git_hooks, "identity": do_identity,
    "claude-overlay": do_claude_overlay, "claude-overlay-retire-env": do_claude_overlay_retire_env,
    "claude-permissions": do_claude_permissions,
    "sandbox-roots": do_sandbox_roots,
    "plugin": do_plugin, "projects-pointer": do_projects_pointer, "home-beacon": do_home_beacon,
    "user-skills": do_user_skills, "launchd": do_launchd,
    "mcp": do_mcp,
}


# --------------------------------------------------------------------------- run

class _Tee(io.StringIO):
    """Keeps what an installer shows before asking (D147), and passes it on when `out` is given."""

    def __init__(self, out=None):
        super().__init__()
        self.out = out

    def write(self, s):
        if self.out is not None:
            self.out.write(s)
        return super().write(s)


def _no_writes(op, path, *args):
    raise RefusedError(f"a preview writes nothing, and this installer wrote before asking ({op} {path})")


def run(name, action, *, home, repo, agent_check=None, isatty=None, confirm=None, now=None,
        which=None, sha=None, surface=None, probe=False, render_list=None,
        app_exists=None, plan=False, approval_file=None) -> int:
    base, _, arg = str(name).partition("=")
    if base not in NAMES or action not in ACTIONS or (arg and base not in ("pin", "shims", "git-hooks", "mcp")) or (
            base == "git-hooks" and arg not in ("", *PUSHGATE_MODES)) or (base == "mcp" and arg and arg not in MCP_HOSTS) or (
            plan and approval_file):
        print(f"usage: installers.py install|uninstall NAME[=ARG]; NAME in {', '.join(NAMES)}",
              file=sys.stderr)
        return 2
    ctx = Ctx(base, arg or None, action, home=home, repo=repo, agent_check=agent_check,
              confirm=confirm, now=now, which=which, sha=sha, surface=surface, probe=probe,
              render_list=render_list, app_exists=app_exists)
    if plan:
        return _run_plan(ctx)
    approved = approval_file is not None
    reasons = preflight(home, agent_check=agent_check, isatty=isatty, approved=approved)
    if pin_lib.is_real_home(home) and not reasons:
        reasons = pin_lib.check_writer(home, confirm_real_home=True, agent_check=agent_check,
                                       approved=approved)
    if approved and not reasons:
        try:
            ctx.approval = approval.load(approval_file, control=ctx.paths()["control"], label=ctx.label(),
                                         now=ctx.utc().timestamp())
        except RefusedError as e:
            reasons = [str(e)]
    if reasons:
        print(f"installer refused: {'; '.join(reasons)}", file=sys.stderr)
        return 4
    if approved:
        ctx.mode, ctx.shown = "approved", _Tee(sys.stdout)
    guard = pin_lib.armed(home) if ctx.real else pin_lib._null()
    try:
        with guard:
            if approved:
                approval.spend(approval_file)
            with contextlib.redirect_stdout(ctx.shown) if approved else contextlib.nullcontext():
                return HANDLERS[base](ctx)
    except RefusedError as e:
        print(f"installer refused: {e}", file=sys.stderr)
        return 4
    except MissingSource as e:
        print(f"nothing to install: {e}", file=sys.stderr)
        return 3
    except (InstallerError, pin_lib.PinError) as e:
        print(f"installer aborted: {e}", file=sys.stderr)
        return 1


def _run_plan(ctx: Ctx) -> int:
    """--plan (D147): the handler runs with every write primitive refusing, and what it shows before
    asking becomes the plan. Needs no person: it can change nothing."""
    ctx.mode, ctx.shown, ctx.planned = "plan", _Tee(), None
    saved, pin_lib._fs = pin_lib._fs, _no_writes
    rc, problem = 1, None
    try:
        with contextlib.redirect_stdout(ctx.shown):
            rc = HANDLERS[ctx.name](ctx)
    except RefusedError as e:
        rc, problem = 4, f"installer refused: {e}"
    except MissingSource as e:
        rc, problem = 3, f"nothing to install: {e}"
    except (InstallerError, pin_lib.PinError) as e:
        rc, problem = 1, f"installer aborted: {e}"
    finally:
        pin_lib._fs = saved
    if problem:
        print(problem, file=sys.stderr)
        return rc
    text = ctx.planned if ctx.planned is not None else ctx.shown.getvalue()
    changes = ctx.planned is not None
    print(json.dumps({"schema_version": 1, "label": ctx.label(), "action": ctx.action, "changes": changes,
                      "risk": APP_RISK.get(ctx.name, "walls"),
                      "plan_sha": approval.plan_sha(ctx.label(), text) if changes else None, "text": text}))
    return 0 if changes else (3 if rc == 3 else rc)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--self-test"]:
        return self_test()
    if len(argv) < 2 or argv[0] not in ACTIONS:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    action, name, rest = argv[0], argv[1], argv[2:]
    sha = surface = approval_file = None
    probe = plan = False
    it = iter(rest)
    for a in it:
        if a == "--probe":
            probe = True
        elif a == "--plan":
            plan = True
        elif a in ("--sha", "--surface", "--approval"):
            v = next(it, None)
            if v is None:
                return 2
            if a == "--sha":
                sha = v
            elif a == "--surface":
                surface = v
            else:
                approval_file = v
        elif a.startswith("--sha="):
            sha = a.split("=", 1)[1]
        elif a.startswith("--surface="):
            surface = a.split("=", 1)[1]
        elif a.startswith("--approval="):
            approval_file = a.split("=", 1)[1]
        else:
            print(f"unknown argument {a}", file=sys.stderr)
            return 2
    return run(name, action, home=Path.home(), repo=VAULT_ROOT, sha=sha, surface=surface,
               probe=probe, plan=plan, approval_file=approval_file)


# --------------------------------------------------------------------------- self-test

FIXTURES = VAULT_ROOT / "09-tools" / "fixtures" / "installer"
HUMAN, AGENT, UNDETERMINED = pin_lib.HUMAN, pin_lib.AGENT, pin_lib.UNDETERMINED
TTY = {"stdin": True, "stdout": True}
FIXED_NOW = dt.datetime(2026, 9, 22, 20, 0, 0, tzinfo=dt.timezone.utc)
_KEEP = object()


def CURSOR_ONLY(name):  # noqa: N802 - a `which` stand-in: only the cursor command exists
    return "/x/cursor" if name == "cursor" else None


def overlay_table(*, grok_probe=_KEEP, extra_loaded_by=()) -> dict:
    """A small surfaces table with the claude-user layer, shaped like the tracked one."""
    rows = [
        {"id": "claude-code", "family": "claude", "install_probe": {"any_of": [{"cmd": "claude"}]}},
        {"id": "cursor", "family": "cursor",
         "install_probe": {"any_of": [{"cmd": "cursor"}, {"path": "/Applications/Cursor.app"}]}},
        {"id": "copilot-vscode", "family": "copilot",
         "install_probe": {"any_of": [{"cmd": "code"}, {"path": "/Applications/Visual Studio Code.app"}]}},
        {"id": "grok-build", "family": "unknown-agent",
         "install_probe": {"any_of": [{"cmd": "grok"}]} if grok_probe is _KEEP else grok_probe},
    ]
    loaded_by = ["claude-code", "cursor", "copilot-vscode", "grok-build", *extra_loaded_by]
    return {"schema_version": 1, "surfaces": rows,
            "layers": [{"id": OVERLAY_LAYER_ID, "loaded_by": loaded_by},
                       {"id": "cursor-user", "loaded_by": ["cursor", "cursor-cli"]}]}


def dist_overlay_env() -> dict:
    """The settings-env overlay the old channel installed: the dist env file without its channel marker."""
    env = {}
    text = (VAULT_ROOT / "00-bootstrap" / "dist" / OVERLAY_ENV_FILE).read_text(encoding="utf-8")
    for ln in text.splitlines():
        m = re.match(r"^export ([A-Z][A-Z0-9_]*)='((?:[^']|'\\'')*)'$", ln)
        if m:
            env[m.group(1)] = m.group(2).replace("'\\''", "'")
    env.pop(OVERLAY_CHANNEL_NAME, None)
    return env


# The installer's Windows path is not built, so these cases cannot pass there. Each names why; nothing here
# changes what an installer does or refuses. The real install also needs a symlink for lib/current.
_POSIX_PATHS = "writes home-relative paths with forward slashes"
_NEWLINES = "text-mode writes turn LF into CRLF, so a byte-exact check or a no-op re-install cannot hold"
_NO_APPROVALS = "approval.py refuses every approved run there on purpose: no owner or mode bits to check"
WINDOWS_NOT_BUILT = {
    "test_codex_managed_block_splices_into_an_existing_table": _NEWLINES,
    "test_allow_path_backup_log_and_byte_exact_uninstall": _NEWLINES,
    "test_codex_managed_block_expands_home_and_refuses_duplicate_tables": _POSIX_PATHS,
    "test_home_beacon_install_and_uninstall": _NEWLINES,
    "test_projects_pointer_install_and_uninstall": _NEWLINES,
    "test_codex_toml_replace_and_uninstall": _POSIX_PATHS,
    "test_desktop_replace_and_byte_exact_uninstall": _POSIX_PATHS,
    "test_install_writes_absolute_pointers_and_uninstalls_exactly": _NEWLINES,
    "test_sessionstart_runs_the_pinned_doctor_in_workspace_sessions": _POSIX_PATHS,
    "test_floor_command_is_bound_to_the_install_home": _POSIX_PATHS,
    "test_an_approval_applies_without_a_terminal_and_is_spent": _NO_APPROVALS,
    "test_bad_approvals_refuse_before_anything_is_written": _NO_APPROVALS,
    "test_changes_since_the_preview_refuse_and_write_nothing": _NO_APPROVALS,
}


def self_test() -> int:
    import contextlib
    import io
    import tempfile
    import unittest

    real_home = pin_lib.passwd_home()

    def build_repo(td: Path) -> Path:
        files = {}
        src = FIXTURES / "repo"
        for f in sorted(src.rglob("*")):
            if f.is_file():
                files[str(f.relative_to(src))] = f.read_bytes()
        # The overlay must yield exactly the TRACKED dist keys, so the real fragment is read
        # (read-only) from this checkout instead of a fixture copy.
        for rel in ("00-bootstrap/dist/settings-user-fragment.json", "00-bootstrap/dist/claude-overlay.env",
                    f"00-bootstrap/dist/git/{EMPLOYER_INC_NAME}"):
            files[rel] = (VAULT_ROOT / rel).read_bytes()
        repo = pin_lib.make_repo(td, files)
        for rel in ("00-bootstrap/dist/ws-hook", "00-bootstrap/dist/ws",
                    "00-bootstrap/dist/cursor-sessionstart.sh"):
            os.chmod(repo / rel, 0o755)
        return repo

    class Base(unittest.TestCase):
        def setUp(self):
            self._saved = (pin_lib._PR_LOADER, pin_lib._fs, os.environ.get("PATH"))
            self.verdict_fake = pin_lib.fake_profile_resolve(AGENT)
            self.surfaces = {"surfaces": []}
            self.verdict_fake.load_table = lambda name, **_kw: self.surfaces
            pin_lib._PR_LOADER = lambda: self.verdict_fake
            self.spy = pin_lib.FsSpy(pin_lib._fs_impl)
            pin_lib._fs = self.spy
            self.td = Path(tempfile.mkdtemp(prefix="installers-"))
            self.home = self.td / "home"
            self.home.mkdir()
            self.repo = build_repo(self.td)
            self.render = json.loads((FIXTURES / "render-list.json").read_text(encoding="utf-8"))
            self.stubs = self.td / "stubs"
            self.stubs.mkdir()
            self.stub_log = self.td / "stub-calls.log"
            for name in ("launchctl", "gh", "osascript"):
                s = self.stubs / name
                s.write_text(f"#!/bin/sh\necho {name} \"$@\" >> '{self.stub_log}'\nexit 0\n")
                os.chmod(s, 0o755)
            os.environ["PATH"] = f"{self.stubs}{os.pathsep}{self._saved[2] or ''}"

        def tearDown(self):
            pin_lib._PR_LOADER, pin_lib._fs = self._saved[0], self._saved[1]
            if self._saved[2] is not None:
                os.environ["PATH"] = self._saved[2]
            for op, p in self.spy.calls:
                self.assertTrue(p.startswith(str(self.td)) or
                                os.path.realpath(p).startswith(os.path.realpath(str(self.td))),
                                f"write outside the test dir: {op} {p}")
            for d, _dirs, _files in os.walk(self.td):
                os.chmod(d, 0o755)
            shutil.rmtree(self.td, ignore_errors=True)

        def run_inst(self, name, action="install", *, verdict=HUMAN, tty=TTY, answer="y", **kw):
            out, err = io.StringIO(), io.StringIO()
            kw.setdefault("render_list", self.render)
            kw.setdefault("which", lambda _n: None)
            kw.setdefault("app_exists", lambda _p: False)
            kw.setdefault("home", self.home)
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = run(name, action, repo=self.repo,
                         agent_check=(lambda v=verdict: dict(v)) if verdict is not None else None,
                         isatty=tty, confirm=lambda _p: answer, now=lambda: FIXED_NOW, **kw)
            return rc, out.getvalue(), err.getvalue()

        def stub_calls(self):
            return self.stub_log.read_text() if self.stub_log.exists() else ""

        def plugin_target(self):
            return self.home / ".claude" / "local-plugins" / "snds-local" / "snds" / "hooks" / "hooks.json"

        def install_pin(self):
            rc, out, err = self.run_inst("pin")
            self.assertIn(rc, (0, 3), out + err)

        def log(self):
            p = self.home / ".config" / "snds-workspace" / "control" / "install-log.jsonl"
            return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []

    class TestInstaller(Base):
        def test_refusal_matrix(self):
            cases = [
                ("agent", dict(verdict=AGENT), "injected verdict: agent"),
                ("undetermined", dict(verdict=UNDETERMINED), "injected verdict: undetermined"),
                ("stdin", dict(tty={"stdin": False, "stdout": True}), "no TTY on stdin"),
                ("stdout", dict(tty={"stdin": True, "stdout": False}), "no TTY on stdout"),
            ]
            for name in NAMES:
                for action in ACTIONS:
                    for label, kw, needle in cases:
                        rc, _o, err = self.run_inst(name, action, **kw)
                        self.assertEqual(rc, 4, f"{name} {action} {label}")
                        self.assertIn("installer refused:", err)
                        self.assertIn(needle, err, f"{name} {action} {label}")

                    def boom():
                        raise ImportError("profile_resolve")
                    pin_lib._PR_LOADER = boom
                    rc, _o, err = self.run_inst(name, action)
                    pin_lib._PR_LOADER = lambda: self.verdict_fake
                    self.assertEqual(rc, 4)
                    self.assertIn("profile_resolve unavailable (ImportError)", err)
            self.assertEqual(self.spy.calls, [])
            self.assertEqual(list(self.home.iterdir()), [])

        def test_real_home_consults_real_verdict(self):
            n = len(self.spy.calls)
            for name in NAMES:
                rc, _o, err = self.run_inst(name, verdict=None, home=real_home)
                self.assertEqual(rc, 4, name)
                self.assertIn("real verdict: agent", err)
            self.assertEqual(len(self.spy.calls), n)

        def test_temp_home_without_injected_verdict_consults_the_real_one(self):
            # pin_lib._PR_LOADER is the agent fake (setUp): no injected verdict must still refuse.
            reasons = preflight(self.home, agent_check=None, isatty=TTY)
            self.assertTrue(any(r.startswith("real verdict: agent") for r in reasons), reasons)

        def test_is_real_home_fails_closed(self):
            saved = pin_lib.passwd_home

            def boom():
                raise KeyError("no passwd entry")
            pin_lib.passwd_home = boom
            try:
                self.assertTrue(pin_lib.is_real_home(self.home))
            finally:
                pin_lib.passwd_home = saved

        def test_allow_path_backup_log_and_byte_exact_uninstall(self):
            tgt = self.plugin_target()
            tgt.parent.mkdir(parents=True)
            original = b'{"hooks": {"hand": "edited"}}\n'
            tgt.write_bytes(original)
            os.chmod(tgt, 0o640)
            rc, out, err = self.run_inst("plugin")
            self.assertEqual(rc, 0, out + err)
            self.assertIn(f"--- {tgt}", out)
            self.assertIn(f"+++ {tgt}", out)
            bak = Path(f"{tgt}.ws-bak.20260922T200000Z")
            self.assertEqual(bak.read_bytes(), original)
            self.assertEqual(tgt.read_bytes(), (self.repo / "00-bootstrap/dist/plugin-hooks.json").read_bytes())
            log = self.log()
            self.assertEqual(len(log), 1)
            self.assertEqual(sorted(log[0]), ["action", "backup", "installer", "pinned_sha",
                                              "sha_after", "sha_before", "target", "ts"])
            self.assertEqual((log[0]["installer"], log[0]["action"], log[0]["backup"]),
                             ("--install-plugin", "install", str(bak)))
            self.assertEqual(self.run_inst("plugin")[0], 3)            # idempotent
            rc, out, err = self.run_inst("plugin", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(tgt.read_bytes(), original)
            self.assertEqual(tgt.stat().st_mode & 0o777, 0o640)
            self.assertEqual(self.log()[-1]["action"], "uninstall")
            self.assertEqual(self.run_inst("plugin", "uninstall")[0], 3)

        def test_projects_pointer_install_and_uninstall(self):
            src = self.repo / PROJECTS_POINTER_SRC
            src.write_text("# ~/Projects pointer fixture\n")
            tgt = self.home / "Projects" / "AGENTS.md"
            rc, out, err = self.run_inst("projects-pointer")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(tgt.read_bytes(), src.read_bytes())
            self.assertEqual(self.run_inst("projects-pointer")[0], 3)       # idempotent
            rc, out, err = self.run_inst("projects-pointer", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertFalse(tgt.exists())

        def test_home_beacon_install_and_uninstall(self):
            src = self.repo / HOME_BEACON_SRC
            src.parent.mkdir(parents=True, exist_ok=True)
            src.write_text("<!-- WORKSPACE-BEACON v3 · claude -->\n- Plain language on every reply.\n")
            tgt = self.home / "AGENTS.md"
            rc, out, err = self.run_inst("home-beacon")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(tgt.read_bytes(), src.read_bytes())
            self.assertEqual(self.run_inst("home-beacon")[0], 3)       # idempotent
            rc, out, err = self.run_inst("home-beacon", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertFalse(tgt.exists())

        def test_codex_beacon_installs_through_shims_codex(self):
            src = self.repo / "00-bootstrap/dist/codex-AGENTS.md"
            src.write_text("<!-- WORKSPACE-BEACON v3 · codex -->\nfixture\n")
            render = {"outputs": [{"id": "beacon-codex", "path": "00-bootstrap/dist/codex-AGENTS.md",
                                   "install_path": "~/.codex/AGENTS.md", "install_mode": "whole-file",
                                   "surface": "codex", "probe": False, "keys": ["whole-file"]}]}
            self.install_pin()
            tgt = self.home / ".codex" / "AGENTS.md"
            tgt.parent.mkdir(parents=True, exist_ok=True)
            tgt.write_text("old beacon\n")
            rc, out, err = self.run_inst("shims=codex", render_list=render)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(tgt.read_bytes(), src.read_bytes())
            rc, out, err = self.run_inst("shims=codex", "uninstall", render_list=render)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(tgt.read_text(), "old beacon\n")

        def test_codex_beacon_keeps_synapse_block(self):
            src = self.repo / "00-bootstrap/dist/codex-AGENTS.md"
            src.write_text("<!-- WORKSPACE-BEACON v3 · codex -->\nfixture\n")
            render = {"outputs": [{"id": "beacon-codex", "path": "00-bootstrap/dist/codex-AGENTS.md",
                                   "install_path": "~/.codex/AGENTS.md", "install_mode": "whole-file",
                                   "surface": "codex", "probe": False, "keys": ["whole-file"]}]}
            self.install_pin()
            tgt = self.home / ".codex" / "AGENTS.md"
            tgt.parent.mkdir(parents=True, exist_ok=True)
            block = "<!-- sy:begin workspace (x) -->\nread it\n<!-- sy:end workspace -->\n"
            tgt.write_text("old beacon\n\n" + block)
            rc, out, err = self.run_inst("shims=codex", render_list=render)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(tgt.read_text(), src.read_text() + "\n" + block)
            self.assertEqual(self.run_inst("shims=codex", render_list=render)[0], 3)  # idempotent

        def test_keep_sy_hooks_keeps_only_synapse_entries(self):
            ours = {"version": 1, "hooks": {"sessionStart": [{"command": "a.sh"}]}}
            old = json.dumps({"version": 1, "hooks": {
                "sessionStart": [{"command": "old.sh"}, {"command": "/x/bin/sy prime cursor /w --hook"}],
                "stop": [{"command": "/x/bin/sy sessions hook stop --surface cursor"}]}}).encode()
            got = keep_sy_hooks(json.loads(json.dumps(ours)), old)
            self.assertEqual(got["hooks"]["sessionStart"],
                             [{"command": "a.sh"}, {"command": "/x/bin/sy prime cursor /w --hook"}])
            self.assertEqual(got["hooks"]["stop"], [{"command": "/x/bin/sy sessions hook stop --surface cursor"}])
            self.assertEqual(keep_sy_hooks(json.loads(json.dumps(got)), json.dumps(got).encode()), got)  # idempotent
            self.assertEqual(keep_sy_hooks(json.loads(json.dumps(ours)), b'{"hooks": {"x": [{"command": "busy sy"}]}}'), ours)

        def test_keep_sy_blocks_without_a_block_is_unchanged(self):
            self.assertEqual(keep_sy_blocks(b"a\n", b"plain\n"), b"a\n")
            self.assertEqual(keep_sy_blocks(b"a\n", None), b"a\n")

        def test_declined_writes_nothing(self):
            self.plugin_target().parent.mkdir(parents=True)
            rc, out, _e = self.run_inst("plugin", answer="n")
            self.assertEqual(rc, 1)
            self.assertIn("not applied", out)
            self.assertEqual(self.spy.calls, [])

        def test_foreign_edit_refuses_uninstall(self):
            self.plugin_target().parent.mkdir(parents=True)
            self.assertEqual(self.run_inst("plugin")[0], 0)
            self.plugin_target().write_text("{}\n")
            rc, _o, err = self.run_inst("plugin", "uninstall")
            self.assertEqual(rc, 4)
            self.assertIn("foreign edits", err)

        def test_launchd_created_then_removed_and_no_stub_called(self):
            plist = self.home / "Library" / "LaunchAgents" / f"{LAUNCHD_LABEL}.plist"
            timer = self.home / "Library" / "LaunchAgents" / f"{REFRESH_LAUNCHD_LABEL}.plist"
            upkeep = self.home / "Library" / "LaunchAgents" / f"{UPKEEP_LAUNCHD_LABEL}.plist"
            rc, out, err = self.run_inst("launchd", which=shutil.which)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(plist.read_bytes(), (self.repo / "00-bootstrap/dist/launchd.plist").read_bytes())
            self.assertEqual(timer.read_bytes(), (self.repo / "00-bootstrap/dist/review-refresh.plist").read_bytes())
            self.assertEqual(upkeep.read_bytes(), (self.repo / "00-bootstrap/dist/upkeep.plist").read_bytes())
            self.assertIsNone(self.log()[0]["backup"])
            rc, out, err = self.run_inst("launchd", "uninstall", which=shutil.which)
            self.assertEqual(rc, 0, out + err)
            self.assertFalse(plist.exists())
            self.assertFalse(timer.exists())
            self.assertFalse(upkeep.exists())
            self.assertEqual(self.stub_calls(), "")

        def test_pin_install_and_uninstall_guard(self):
            self.install_pin()
            base = self.home / ".config" / "snds-workspace"
            self.assertTrue(os.access(base / "bin" / "ws-hook", os.X_OK))
            self.assertEqual(self.run_inst("pin")[0], 3)
            sj = self.home / ".claude" / "settings.json"
            sj.parent.mkdir(parents=True)
            sj.write_text(json.dumps({"env": {"WS_HOOK": "~/.config/snds-workspace/bin/ws-hook"}}))
            rc, _o, err = self.run_inst("pin", "uninstall")
            self.assertEqual(rc, 4)
            self.assertIn("bin/ws-hook", err)
            sj.write_text("{}\n")
            rc, out, err = self.run_inst("pin", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertFalse(os.path.lexists(base / "lib" / "current"))
            self.assertFalse((base / "bin" / "ws-hook").exists())

        def test_shims_cursor_pin_first_probe_merge_and_retired_cleanup(self):
            # 2026-09-25: the retired-script note used to send Sean to --uninstall-shims=cursor, which
            # rolled hooks.json back to its pre-guard backup. The install now retires the scripts.
            hooks = self.home / ".cursor" / "hooks.json"
            hooks.parent.mkdir(parents=True)
            hooks.write_text('{"version": 1, "hooks": {"stop": [{"command": "mine"}]}}\n')
            original = hooks.read_bytes()
            retired = self.home / ".claude" / "hooks" / "cursor-reassert.sh"
            retired.parent.mkdir(parents=True)
            retired.write_text("#!/bin/sh\n")
            rc, out, err = self.run_inst("shims=cursor")
            self.assertEqual(rc, 0, out + err)
            self.assertIn("pin missing: installing it first", out)
            self.assertFalse(retired.exists(), "the install retires the wave-0 Cursor script")
            self.assertTrue(list(retired.parent.glob("cursor-reassert.sh.ws-bak.*")))
            self.assertTrue((self.home / ".config/snds-workspace/lib/current").exists())
            self.assertEqual(hooks.read_bytes(),
                             (self.repo / "00-bootstrap/dist/cursor-hooks.json").read_bytes())
            script = self.home / ".claude" / "hooks" / "cursor-sessionstart.sh"
            self.assertTrue(os.access(script, os.X_OK))
            after_shims = hooks.read_bytes()
            rc, out, err = self.run_inst("shims=cursor", probe=True)
            self.assertEqual(rc, 0, out + err)
            merged = json.loads(hooks.read_text())
            cmds = [e["command"] for e in merged["hooks"]["sessionStart"]]
            self.assertEqual(len(cmds), 2)
            self.assertTrue(any("ws-hook" in c and "--probe" in c for c in cmds))
            rc, out, err = self.run_inst("shims=cursor", "uninstall", probe=True)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(hooks.read_bytes(), after_shims)
            rc, out, err = self.run_inst("shims=cursor", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(hooks.read_bytes(), original)
            self.assertFalse(script.exists())
            self.assertEqual(retired.read_text(), "#!/bin/sh\n", "uninstall is a pure rollback")

        def test_shims_codex_retires_listed_entries_and_keeps_the_rest(self):
            # 2026-11-18: the orphan ~/.codex/hooks/workspace-sessionstart.sh printed `[ws-bootstrap...]`,
            # which Codex parses as JSON and drops. The table's `retires` list takes it (and the superseded
            # sweep entry) out of hooks.json; Sean's own entry and Synapse's stay; uninstall is byte-exact.
            hooks = self._codex_probe_world(existing=False)
            sweep = "$HOME/.config/snds-workspace/bin/ws-hook sweep --host codex"
            orphan = f"'{self.home}/.codex/hooks/workspace-sessionstart.sh'"
            sy = "/usr/local/bin/sy prime codex /x --hook"
            hooks.parent.mkdir(parents=True)
            hooks.write_text(merge_settings.dump({"hooks": {
                "SessionStart": [{"hooks": [{"type": "command", "command": orphan, "timeout": 15}]},
                                 {"hooks": [{"type": "command", "command": sweep, "timeout": 10}]},
                                 {"hooks": [{"type": "command", "command": "my-own-start", "timeout": 9}]},
                                 {"hooks": [{"command": sy, "timeout": 30, "type": "command"}]}],
                "UserPromptSubmit": [{"hooks": [{"type": "command",
                                                 "command": f"'{self.home}/.codex/hooks/workspace-reassert.sh'"}]}]}}))
            original = hooks.read_bytes()
            self.render["outputs"][0]["retires"] = ["~/.codex/hooks/workspace-sessionstart.sh",
                                                    "~/.codex/hooks/workspace-reassert.sh", sweep]
            rc, out, err = self.run_inst("shims=codex")
            self.assertEqual(rc, 0, out + err)
            got = json.loads(hooks.read_text())["hooks"]
            starts = [h["command"] for e in got["SessionStart"] for h in e["hooks"]]
            self.assertNotIn(orphan, starts)
            self.assertNotIn(sweep, starts)
            self.assertIn("my-own-start", starts)
            self.assertIn(sy, starts)
            self.assertIn("$HOME/.config/snds-workspace/bin/ws-hook --host codex --event session-start", starts)
            self.assertNotIn("UserPromptSubmit", got, "an event left empty by a retirement goes too")
            self.assertEqual(self.run_inst("shims=codex")[0], 3, "a second install is a no-op")
            rc, out, err = self.run_inst("shims=codex", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(hooks.read_bytes(), original)

        def _codex_probe_world(self, *, existing=True):
            """The Codex shims + probe outputs merged into one ~/.codex/hooks.json (the Work MBP case)."""
            dist = self.repo / "00-bootstrap" / "dist"
            (dist / "probe").mkdir(exist_ok=True)
            ws_hook = "$HOME/.config/snds-workspace/bin/ws-hook"
            (dist / "codex-hooks.json").write_text(merge_settings.dump({"hooks": {
                "PreToolUse": [{"matcher": "^Bash$", "hooks": [
                    {"type": "command", "command": f"{ws_hook} --host codex --event pre-tool", "timeout": 5}]}],
                "SessionStart": [{"hooks": [
                    {"type": "command", "command": f"{ws_hook} --host codex --event session-start", "timeout": 5}]}]}}))
            (dist / "probe" / "codex.json").write_bytes((VAULT_ROOT / "00-bootstrap/dist/probe/codex.json").read_bytes())
            self.render = {"outputs": [
                {"id": "codex-user-hooks", "path": "00-bootstrap/dist/codex-hooks.json",
                 "install_path": "~/.codex/hooks.json", "install_mode": "merge-hook-entries", "surface": "codex",
                 "probe": False, "keys": ["hooks"]},
                {"id": "probe-codex", "path": "00-bootstrap/dist/probe/codex.json",
                 "install_path": "~/.codex/hooks.json", "install_mode": "merge-hook-entries", "surface": "codex",
                 "probe": True, "keys": ["hooks"]}]}
            hooks = self.home / ".codex" / "hooks.json"
            if existing:
                hooks.parent.mkdir(parents=True)
                hooks.write_text(merge_settings.dump({"hooks": {"SessionStart": [
                    {"hooks": [{"type": "command", "command": "my-own-start", "timeout": 9}]}]}}))
            return hooks

        def _probe_cmds(self, path):
            text = path.read_text()
            return [ln for ln in text.splitlines() if "--probe" in ln]

        def test_probe_under_shims_uninstall_removes_only_probe_entries(self):
            hooks = self._codex_probe_world()
            original = hooks.read_bytes()
            self.assertEqual(self.run_inst("shims=codex", probe=True)[0], 0)
            self.assertTrue(self._probe_cmds(hooks))
            rc, out, err = self.run_inst("shims=codex")
            self.assertEqual(rc, 0, out + err)
            with_both = json.loads(hooks.read_text())
            # what the shims alone would have made of the original file
            frag, _ = merge_settings.expand_home_strings(
                json.loads((self.repo / "00-bootstrap/dist/codex-hooks.json").read_text()), self.home)
            shims_only = merge_settings.dump(merge_settings.merge_hook_entries(json.loads(original), frag)).encode()
            rc, out, err = self.run_inst("shims=codex", "uninstall", probe=True)
            self.assertEqual(rc, 0, out + err)
            self.assertNotIn("uninstall that first", err)
            self.assertIn("removing only this installer's entries", out)
            self.assertEqual(self._probe_cmds(hooks), [])
            self.assertEqual(hooks.read_bytes(), shims_only)
            after = json.loads(hooks.read_text())
            for ev in ("SessionStart", "PreToolUse"):
                self.assertEqual([e for e in after["hooks"][ev]],
                                 [e for e in with_both["hooks"][ev]
                                  if not any("--probe" in h.get("command", "") for h in e.get("hooks", []))], ev)
            rec = self.log()[-1]
            self.assertEqual((rec["action"], rec["installer"]), ("remove-layer", "--uninstall-shims=codex --probe"))
            self.assertEqual(rec["removed_installers"], ["--install-shims=codex --probe"])
            self.assertEqual(self.run_inst("shims=codex", "uninstall", probe=True)[0], 3)   # layer is gone
            # a later probe reinstall goes on top and rolls back byte for byte
            removed = hooks.read_bytes()
            self.assertEqual(self.run_inst("shims=codex", probe=True)[0], 0)
            self.assertTrue(self._probe_cmds(hooks))
            self.assertEqual(self.run_inst("shims=codex", "uninstall", probe=True)[0], 0)
            self.assertEqual(hooks.read_bytes(), removed)
            self.assertEqual(self.log()[-1]["action"], "uninstall")
            # the shims layer was rebased: its own uninstall is still a byte-exact rollback, without probes
            rc, out, err = self.run_inst("shims=codex", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(hooks.read_bytes(), original)

        def test_probe_on_top_of_shims_is_byte_exact(self):
            hooks = self._codex_probe_world()
            original = hooks.read_bytes()
            self.assertEqual(self.run_inst("shims=codex")[0], 0)
            after_shims = hooks.read_bytes()
            self.assertEqual(self.run_inst("shims=codex", probe=True)[0], 0)
            self.assertNotEqual(hooks.read_bytes(), after_shims)
            rc, out, err = self.run_inst("shims=codex", "uninstall", probe=True)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(hooks.read_bytes(), after_shims)
            self.assertEqual(self.log()[-1]["action"], "uninstall")
            self.assertEqual(self.run_inst("shims=codex", "uninstall")[0], 0)
            self.assertEqual(hooks.read_bytes(), original)

        def test_probe_created_file_under_shims(self):
            hooks = self._codex_probe_world(existing=False)
            self.assertEqual(self.run_inst("shims=codex", probe=True)[0], 0)
            self.assertEqual(self.run_inst("shims=codex")[0], 0)
            rc, out, err = self.run_inst("shims=codex", "uninstall", probe=True)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(self._probe_cmds(hooks), [])
            self.assertIn("--event pre-tool", hooks.read_text())
            rc, out, err = self.run_inst("shims=codex", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertFalse(hooks.exists(), "the file neither layer found is removed again")

        def test_probe_under_whole_file_shims_cursor(self):
            # the Cursor shims replace hooks.json whole, so no probe entry is left to remove: the layer
            # record goes, the file is untouched, and the shims rollback returns the pre-probe bytes
            hooks = self.home / ".cursor" / "hooks.json"
            hooks.parent.mkdir(parents=True)
            hooks.write_text('{"version": 1, "hooks": {"stop": [{"command": "mine"}]}}\n')
            original = hooks.read_bytes()
            self.assertEqual(self.run_inst("shims=cursor", probe=True)[0], 0)
            self.assertEqual(self.run_inst("shims=cursor")[0], 0)
            after_shims = hooks.read_bytes()
            rc, out, err = self.run_inst("shims=cursor", "uninstall", probe=True)
            self.assertEqual(rc, 0, out + err)
            self.assertIn("none were left", out)
            self.assertEqual(hooks.read_bytes(), after_shims)
            self.assertEqual(self.run_inst("shims=cursor", "uninstall")[0], 0)
            self.assertEqual(hooks.read_bytes(), original)

        def test_strip_probe_entries_shapes(self):
            grouped = {"hooks": {"Stop": [{"hooks": [
                {"type": "command", "command": "/h/.config/snds-workspace/bin/ws-hook --host auto --event stop --probe"},
                {"type": "command", "command": "keep-me"}]}]}}
            new, n = strip_probe_entries(grouped)
            self.assertEqual((n, new["hooks"]["Stop"]), (1, [{"hooks": [{"type": "command", "command": "keep-me"}]}]))
            flat = {"version": 1, "hooks": {"stop": [{"command": "x ws-hook --event stop --probe"}], "keep": []}}
            new, n = strip_probe_entries(flat)
            self.assertEqual((n, new), (1, {"version": 1, "hooks": {"keep": []}}))
            other = {"hooks": {"Stop": [{"command": "ws-hook --event stop"}, {"command": "my --probe tool"}]}}
            self.assertEqual(strip_probe_entries(other), (other, 0))

        def _seed_overlay_ready(self, probe_env=False, probe=True, config_hooks=True, env_file_pin=True):
            self.install_pin()
            self._seed_pinned_ws_hook(env_file_pin)
            self.surfaces = overlay_table()
            self._seed_gitcaps(config_hooks)
            if probe:
                self._seed_probe("cursor", probe_env)

        def _seed_pinned_ws_hook(self, env_file=True):
            """The fixture pin archives a synthetic repo with no ws_hook.py; give lib/current one that does
            (or does not) carry the D-W1-4 env-file step."""
            lib = (self.home / ".config/snds-workspace/lib/current").resolve()
            tools = lib / "09-tools"
            for d in (lib, tools):
                if d.exists():
                    d.chmod(0o755)
            tools.mkdir(parents=True, exist_ok=True)
            f = tools / "ws_hook.py"
            if f.exists():
                f.chmod(0o644)
            f.write_text("def env_file(host, payload):\n    return 'noop'\n" if env_file else "# pre-D4 pin\n")

        def test_overlay_refuses_a_pin_without_the_env_file_step(self):
            self._seed_overlay_ready(env_file_pin=False)
            rc, _o, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertNotEqual(rc, 0)
            self.assertIn("predates the env-file step", err)

        def _seed_gitcaps(self, config_hooks=True, present=True):
            f = self.repo / PROBES_DIR / "git@dev-a.json"
            f.parent.mkdir(parents=True, exist_ok=True)
            if not present:
                f.unlink(missing_ok=True)
                return
            f.write_text(json.dumps({"schema_version": 1, "surface": "git", "device": "dev-a",
                                     "git_version": "2.54.0" if config_hooks else "2.50.1", "hasconfig": True,
                                     "config_hooks": config_hooks, "recorded_at": "2026-09-24"}))

        def _seed_probe(self, surface, env=False):
            d = self.repo / PROBES_DIR
            d.mkdir(parents=True, exist_ok=True)
            rec = json.loads((FIXTURES / "probe-cursor.json").read_text())
            rec["surface"] = surface
            rec["env_probe"]["env_presence"]["WS_CLAUDE_OVERLAY"] = env
            (d / f"{surface}@dev-a.json").write_text(json.dumps(rec))

        def overlay_ctx(self, which=lambda _n: None, app_exists=lambda _p: False):
            return Ctx("claude-overlay", None, "install", home=self.home, repo=self.repo,
                       agent_check=None, confirm=None, now=None, which=which, sha=None,
                       surface=None, probe=False, render_list=None, app_exists=app_exists)

        def test_codex_managed_block_expands_home_and_refuses_duplicate_tables(self):
            frag = VAULT_ROOT / "00-bootstrap" / "dist" / "codex-config-fragment.toml"
            (self.repo / "00-bootstrap/dist").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(frag, self.repo / "00-bootstrap/dist/codex-config-fragment.toml")
            out = {"id": "codex-config-fragment", "path": "00-bootstrap/dist/codex-config-fragment.toml",
                   "install_path": "~/.codex/config.toml", "install_mode": "managed-block"}
            ctx = Ctx("shims", "codex", "install", home=self.home, repo=self.repo, agent_check=None,
                      confirm=lambda *_a: True, now=None, which=None, sha=None, surface="codex", probe=False,
                      render_list=None, app_exists=None)
            cfg = self.home / ".codex" / "config.toml"
            cfg.parent.mkdir(parents=True, exist_ok=True)
            cfg.write_text('model = "x"\n')
            _dst, state = _render_target(ctx, out)
            text = state[1].decode("utf-8")
            self.assertIn(f'"{self.home}/.config/snds-workspace/telemetry"', text)
            self.assertNotIn('"~/', text)
            cfg.write_text('[sandbox_workspace_write]\nwritable_roots = ["/tmp/x"]\n')
            try:
                import tomllib  # noqa: F401
            except ImportError:
                self.skipTest("tomllib needs python 3.11 (the duplicate-table refusal is best effort before)")
            with self.assertRaises(InstallerError) as cm:
                _render_target(ctx, out)
            self.assertIn("sandbox_workspace_write", str(cm.exception))
            self.assertIn("writable_roots", str(cm.exception))

        def test_claude_permissions_merge_and_uninstall(self):
            sj = self.home / ".claude" / "settings.json"
            sj.parent.mkdir(parents=True, exist_ok=True)
            mine = {"permissions": {"deny": ["Bash(rm -rf /)"]}, "env": {"EDITOR": "vi"}}
            sj.write_text(json.dumps(mine, indent=2) + "\n")
            before = sj.read_bytes()
            fake = {"deny": ["Read(/x/emp/**)", "Bash(rm -rf /)"], "ask": ["Edit(/x/emp2/**)"]}
            saved = globals()["_permission_rules"]
            globals()["_permission_rules"] = lambda _ctx: fake
            try:
                rc, out, err = self.run_inst("claude-permissions")
                self.assertEqual(rc, 0, out + err)
                got = json.loads(sj.read_text())
                self.assertEqual(got["permissions"]["deny"], ["Bash(rm -rf /)", "Read(/x/emp/**)"])  # kept + added, no dup
                self.assertEqual(got["permissions"]["ask"], ["Edit(/x/emp2/**)"])
                self.assertEqual(got["env"], {"EDITOR": "vi"})
                self.assertEqual(self.run_inst("claude-permissions")[0], 3)                      # nothing to do
                rc, out, err = self.run_inst("claude-permissions", "uninstall")
                self.assertEqual(rc, 0, out + err)
                self.assertEqual(sj.read_bytes(), before)                                         # byte-exact
            finally:
                globals()["_permission_rules"] = saved

        def test_codex_managed_block_splices_into_an_existing_table(self):
            # Work MBP 2026-09-24: the Codex app had written its own [shell_environment_policy.set].
            try:
                import tomllib
            except ImportError:
                self.skipTest("tomllib needs python 3.11")
            frag = VAULT_ROOT / "00-bootstrap" / "dist" / "codex-config-fragment.toml"
            (self.repo / "00-bootstrap/dist").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(frag, self.repo / "00-bootstrap/dist/codex-config-fragment.toml")
            out = {"id": "codex-config-fragment", "path": "00-bootstrap/dist/codex-config-fragment.toml",
                   "install_path": "~/.codex/config.toml", "install_mode": "managed-block"}
            ctx = Ctx("shims", "codex", "install", home=self.home, repo=self.repo, agent_check=None,
                      confirm=lambda *_a: True, now=None, which=None, sha=None, surface="codex", probe=False,
                      render_list=None, app_exists=None)
            cfg = self.home / ".codex" / "config.toml"
            cfg.parent.mkdir(parents=True, exist_ok=True)
            user = 'model = "x"\n\n[shell_environment_policy.set]\nAPP_KEY = "app"\n\n[features]\nx = true\n'
            cfg.write_text(user)
            _dst, state = _render_target(ctx, out)
            text = state[1].decode("utf-8")
            doc = tomllib.loads(text)
            self.assertEqual(doc["shell_environment_policy"]["set"]["APP_KEY"], "app")      # user key kept
            self.assertIn("WS_SURFACE_FAMILY", doc["shell_environment_policy"]["set"])      # spliced in
            self.assertIn("writable_roots", doc["sandbox_workspace_write"])                  # rest stays in the block
            self.assertEqual(text.count("[shell_environment_policy.set]"), 1)
            self.assertTrue(any(ln.endswith(SPLICE_TAG) for ln in text.splitlines() if "WS_SURFACE_FAMILY" in ln))
            cfg.write_text(text)
            _dst, again = _render_target(ctx, out)                                          # reinstall: idempotent
            self.assertEqual(again[1].decode("utf-8"), text)
            cfg.write_text(user.replace('APP_KEY = "app"', 'WS_SURFACE_FAMILY = "mine"'))
            with self.assertRaises(InstallerError) as cm:                                   # a real clash refuses
                _render_target(ctx, out)
            self.assertIn("WS_SURFACE_FAMILY", str(cm.exception))
            hand = user.replace('APP_KEY = "app"', 'WS_SURFACE_FAMILY = "codex"\nAPP_KEY = "app"')
            cfg.write_text(hand)                                                            # same value by hand: adopted
            _dst, adopt = _render_target(ctx, out)
            text = adopt[1].decode("utf-8")
            self.assertEqual(tomllib.loads(text)["shell_environment_policy"]["set"]["APP_KEY"], "app")
            self.assertEqual(text.count("WS_SURFACE_FAMILY"), 1)
            self.assertTrue(any(ln.endswith(SPLICE_TAG) for ln in text.splitlines() if "WS_SURFACE_FAMILY" in ln))
            cfg.write_text(text)
            self.assertEqual(_render_target(ctx, out)[1][1].decode("utf-8"), text)

        def test_overlay_replace_end_to_end(self):
            self._seed_overlay_ready()
            sj = self.home / ".claude" / "settings.json"
            sj.parent.mkdir(parents=True, exist_ok=True)
            stale = (FIXTURES / "settings-v1-stale.json").read_bytes()
            sj.write_bytes(stale)
            rc, out, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 0, out + err)
            got = json.loads(sj.read_text())
            self.assertEqual(got["env"], json.loads(stale)["env"])     # D-W1-4: install never touches env
            self.assertEqual(got["model"], "fixture")
            envf = self.home / ".config/snds-workspace" / OVERLAY_ENV_FILE
            self.assertEqual(envf.read_bytes(), (self.repo / "00-bootstrap/dist/claude-overlay.env").read_bytes())
            self.assertEqual(envf.stat().st_mode & 0o777, 0o644)
            cmds = [h["command"] for g in got["hooks"]["SessionStart"] for h in g["hooks"]]
            self.assertEqual(sum("workspace-sessionstart" in c for c in cmds), 1)
            self.assertEqual(sum(ENV_FILE_HOOK in c for c in cmds), 1)    # the env-file entry
            self.assertIn("my-own-hook.sh", " ".join(cmds))               # user hook kept
            ni = self.home / ".config/snds-workspace/git" / EMPLOYER_INC_NAME
            self.assertIn("useConfigOnly = true", ni.read_text())          # the employer identity include
            self.assertTrue((self.home / ".config/snds-workspace/git/claude-identity.inc").is_file())
            self.assertTrue((self.home / ".config/snds-workspace/gh-claude/config.yml").is_file())
            self.assertEqual(self.run_inst("claude-overlay", which=CURSOR_ONLY)[0], 3)
            rc, out, err = self.run_inst("claude-overlay", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(sj.read_bytes(), stale)

        def test_overlay_refusals(self):
            rc, _o, err = self.run_inst("claude-overlay")
            self.assertEqual(rc, 4)
            self.assertIn("bin/ws-hook", err)
            self._seed_overlay_ready(probe=False)
            rc, _o, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 4)
            self.assertIn("probe record missing", err)
            self._seed_overlay_ready(probe_env=True)
            rc, _o, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 4)
            self.assertIn("env import", err)
            self._seed_overlay_ready()
            rc, _o, err = self.run_inst("claude-overlay",
                                        which=lambda n: f"/x/{n}" if n in ("cursor", "code") else None)
            self.assertEqual(rc, 4)
            self.assertIn("copilot-vscode@dev-a", err)
            self.assertNotIn("cursor@dev-a", err)

        def test_overlay_personal_mbp_shape_proceeds_past_a_non_overlay_settings_env_import(self):
            # Personal MBP 2026-09-24: Grok Build (and Codex) shells carry names from Claude's settings env.
            # D4 refused the settings-env overlay there; the env-file channel puts no overlay name in the
            # settings env, so only a leaked OVERLAY name refuses now (D-W1-4).
            self._seed_overlay_ready()
            grok = lambda n: f"/x/{n}" if n in ("grok", "claude") else None  # noqa: E731
            self._seed_probe("grok-build")
            sj = self.home / ".claude" / "settings.json"
            sj.parent.mkdir(parents=True, exist_ok=True)
            sj.write_text(json.dumps({"env": {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_WORKSPACE_VAULT": "1"}}))
            f = self.repo / PROBES_DIR / "grok-build@dev-a.json"
            rec = json.loads(f.read_text())
            rec["env_probe"]["env_marker_names"] = ["CLAUDE_CODE_DISABLE_AUTO_MEMORY", "CLAUDE_WORKSPACE_VAULT",
                                                    "GROK_AGENT"]
            f.write_text(json.dumps(rec))
            rc, out, err = self.run_inst("claude-overlay", which=grok)
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(json.loads(sj.read_text())["env"],
                             {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "CLAUDE_WORKSPACE_VAULT": "1"})
            self.assertEqual(self.run_inst("claude-overlay", "uninstall")[0], 0)
            # An overlay name in Claude's settings env that the other shell also carries still refuses.
            sj.write_text(json.dumps({"env": {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "GH_CONFIG_DIR": "/x/gh"}}))
            rec["env_probe"]["env_marker_names"] += ["GH_CONFIG_DIR"]
            f.write_text(json.dumps(rec))
            rc, _o, err = self.run_inst("claude-overlay", which=grok)
            self.assertEqual(rc, 4)
            self.assertIn("env import of Claude settings env (GH_CONFIG_DIR)", err)
            self.assertNotIn("CLAUDE_CODE_DISABLE_AUTO_MEMORY", err)

        def test_overlay_refuses_when_the_channel_marker_reached_another_host(self):
            self._seed_overlay_ready()
            d = self.repo / PROBES_DIR
            codex = json.loads((FIXTURES / "probe-cursor.json").read_text())
            codex["surface"] = "codex"
            codex["hook_probe"] = {"status": "recorded", "events": {"session-start": {
                "env_marker_names": ["CODEX_THREAD_ID", OVERLAY_CHANNEL_NAME], "env_presence": {}}}}
            (d / "codex@dev-a.json").write_text(json.dumps(codex))
            self.surfaces = dict(overlay_table(), surfaces=overlay_table()["surfaces"] + [
                {"id": "codex", "family": "codex"}])
            rc, _o, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 4)
            self.assertIn(f"probe codex@dev-a shows {OVERLAY_CHANNEL_NAME}", err)
            (d / "codex@dev-a.json").unlink()
            claude = json.loads((FIXTURES / "probe-cursor.json").read_text())
            claude["surface"] = "claude-code"
            claude["env_probe"]["env_presence"][OVERLAY_CHANNEL_NAME] = True
            (d / "claude-code@dev-a.json").write_text(json.dumps(claude))
            rc, out, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)   # Claude's own record is the point
            self.assertEqual(rc, 0, out + err)

        def _seed_live_channel_probe(self, present=True, via="env_probes"):
            rec = json.loads((FIXTURES / "probe-cursor.json").read_text())
            rec["surface"] = "claude-code"
            view = dict(rec["env_probe"], env_marker_names=["AI_AGENT", "WS_CLAUDE_OVERLAY"]
                        + ([OVERLAY_CHANNEL_NAME] if present else []))
            if via == "env_probes":
                rec["env_probes"] = {"agent-shell": view}
            else:
                rec["env_probe"] = view
            d = self.repo / PROBES_DIR
            d.mkdir(parents=True, exist_ok=True)
            (d / "claude-code@dev-a.json").write_text(json.dumps(rec))

        def test_work_mbp_migration_install_then_retire_with_no_gap(self):
            self._seed_overlay_ready()
            sj = self.home / ".claude" / "settings.json"
            sj.parent.mkdir(parents=True, exist_ok=True)
            envf = (self.repo / "00-bootstrap/dist/claude-overlay.env").read_text()
            old_env = {"EDITOR": "vi", "CLAUDE_WORKSPACE_VAULT": "1", "WS_CLAUDE_OVERLAY": "v5",
                       "WS_SURFACE_FAMILY": "claude", "GH_CONFIG_DIR": "/h/gh", "GIT_CONFIG_COUNT": "2",
                       "GIT_CONFIG_KEY_0": "a.b", "GIT_CONFIG_VALUE_0": "c", "GIT_CONFIG_KEY_1": "d.e",
                       "GIT_CONFIG_VALUE_1": "f", "WS_OTHER": "kept", "GIT_CONFIG_PARAMETERS": "kept"}
            sj.write_text(json.dumps({"permissions": {"deny": ["Bash(x)"]}, "env": old_env, "model": "m"}, indent=2) + "\n")
            original = sj.read_bytes()
            # Retire before the new channel exists: refused, nothing written.
            rc, _o, err = self.run_inst("claude-overlay-retire-env")
            self.assertEqual(rc, 4)
            self.assertIn(OVERLAY_ENV_FILE, err)
            self.assertIn("env-file", err)
            self.assertEqual(sj.read_bytes(), original)
            # 1. Install the new channel: the old settings env is kept (no gap).
            rc, out, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 0, out + err)
            installed = sj.read_bytes()
            self.assertEqual(json.loads(installed)["env"], old_env)
            self.assertTrue("export WS_OVERLAY_CHANNEL='env-file'" in envf)
            # 2. Retire without a live probe: refused.
            rc, _o, err = self.run_inst("claude-overlay-retire-env")
            self.assertEqual(rc, 4)
            self.assertIn(f"claude-code@dev-a.json has no env probe with {OVERLAY_CHANNEL_NAME}", err)
            self._seed_live_channel_probe(present=False)
            self.assertEqual(self.run_inst("claude-overlay-retire-env")[0], 4)
            self.assertEqual(sj.read_bytes(), installed)
            # 3. A live probe from a Claude shell shows the channel: retire removes only overlay names.
            self._seed_live_channel_probe(present=True)
            rc, out, err = self.run_inst("claude-overlay-retire-env")
            self.assertEqual(rc, 0, out + err)
            got = json.loads(sj.read_text())
            self.assertEqual(got["env"], {"EDITOR": "vi", "CLAUDE_WORKSPACE_VAULT": "1", "WS_OTHER": "kept",
                                          "GIT_CONFIG_PARAMETERS": "kept"})
            self.assertEqual(got["permissions"], {"deny": ["Bash(x)"]})
            self.assertEqual(got["model"], "m")
            self.assertEqual(got["hooks"], json.loads(installed)["hooks"])
            self.assertEqual(self.run_inst("claude-overlay-retire-env")[0], 3)     # nothing left to retire
            # The overlay uninstall waits for the retire uninstall; that one restores the bytes exactly.
            rc, _o, err = self.run_inst("claude-overlay", "uninstall")
            self.assertEqual(rc, 4)
            self.assertIn("claude-overlay-retire-env", err)
            rc, out, err = self.run_inst("claude-overlay-retire-env", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(sj.read_bytes(), installed)
            rc, out, err = self.run_inst("claude-overlay", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(sj.read_bytes(), original)
            self.assertFalse((self.home / ".config/snds-workspace" / OVERLAY_ENV_FILE).exists())

        def test_retire_drops_an_env_block_that_held_only_the_overlay(self):
            self._seed_overlay_ready()
            sj = self.home / ".claude" / "settings.json"
            sj.parent.mkdir(parents=True, exist_ok=True)
            sj.write_text(json.dumps({"env": {"WS_CLAUDE_OVERLAY": "v5", "GIT_CONFIG_COUNT": "0"}}))
            self.assertEqual(self.run_inst("claude-overlay", which=CURSOR_ONLY)[0], 0)
            self._seed_live_channel_probe(via="env_probe")
            rc, out, err = self.run_inst("claude-overlay-retire-env")
            self.assertEqual(rc, 0, out + err)
            self.assertNotIn("env", json.loads(sj.read_text()))

        def test_retire_refuses_without_the_env_file_hook_entry(self):
            self._seed_overlay_ready()
            self._seed_live_channel_probe()
            base = self.home / ".config/snds-workspace"
            (base / OVERLAY_ENV_FILE).write_text("x")
            sj = self.home / ".claude" / "settings.json"
            sj.parent.mkdir(parents=True, exist_ok=True)
            sj.write_text(json.dumps({"env": {"WS_CLAUDE_OVERLAY": "v5"}, "hooks": {}}))
            rc, _o, err = self.run_inst("claude-overlay-retire-env")
            self.assertEqual(rc, 4)
            self.assertIn("no `ws-hook env-file` SessionStart entry", err)
            self.assertNotIn(OVERLAY_ENV_FILE + " not installed", err)
            self.assertNotIn("no env probe", err)

        def test_overlay_reads_every_per_via_env_probe(self):
            self._seed_overlay_ready()
            f = self.repo / PROBES_DIR / "cursor@dev-a.json"
            rec = json.loads(f.read_text())
            clean = dict(rec["env_probe"])
            rec["env_probes"] = {"terminal": clean,
                                 "run_in_terminal": dict(clean, env_presence={"WS_CLAUDE_OVERLAY": True})}
            f.write_text(json.dumps(rec))                        # the latest env_probe is clean; an older via is not
            rc, _o, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 4)
            self.assertIn("WS_CLAUDE_OVERLAY present", err)

        def test_overlay_refuses_git_without_config_hooks(self):
            self._seed_overlay_ready(config_hooks=False)
            rc, _o, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 4)
            self.assertIn("no config-based hooks (git 2.50.1", err)
            self._seed_gitcaps(present=False)
            rc, _o, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 4)
            self.assertIn("git capability record missing", err)
            self._seed_gitcaps(config_hooks=True)
            rc, out, err = self.run_inst("claude-overlay", which=CURSOR_ONLY)
            self.assertEqual(rc, 0, out + err)

        # T10 rerun L-09: the probe list comes from surfaces.json, not a hard-coded list.
        def test_overlay_probe_list_skips_an_uninstalled_cursor(self):
            self._seed_overlay_ready(probe=False)
            reasons = overlay_refusals(self.overlay_ctx())
            self.assertEqual(reasons, [])
            self.assertFalse(any("cursor@" in r for r in reasons), reasons)
            rc, out, err = self.run_inst("claude-overlay")          # no Cursor, no probe record
            self.assertEqual(rc, 0, out + err)

        def test_overlay_probe_list_requires_an_installed_non_claude_surface(self):
            self._seed_overlay_ready(probe=False)
            ctx = self.overlay_ctx(which=lambda n: f"/x/{n}" if n in ("grok", "claude") else None)
            reasons = overlay_refusals(ctx)
            self.assertIn(f"probe record missing: {PROBES_DIR}/grok-build@dev-a.json", reasons)
            self.assertFalse(any("claude-code@" in r for r in reasons), reasons)   # Claude family
            self.assertFalse(any("cursor@" in r or "copilot-vscode@" in r for r in reasons), reasons)
            self._seed_probe("grok-build", env=True)
            self.assertTrue(any("probe grok-build@dev-a shows env import" in r
                                for r in overlay_refusals(ctx)))
            self._seed_probe("grok-build")
            self.assertEqual(overlay_refusals(ctx), [])

        def test_overlay_probe_list_fails_closed_when_install_state_is_unknown(self):
            self._seed_overlay_ready(probe=False)
            missing = f"probe record missing: {PROBES_DIR}/grok-build@dev-a.json"
            unknown_probes = (None, {}, {"any_of": []}, {"any_of": [{"bundle": "x"}]},
                              {"any_of": [{"path": "Applications/Grok.app"}]})
            for probe in unknown_probes:
                self.surfaces = overlay_table(grok_probe=probe)
                self.assertIn(missing, overlay_refusals(self.overlay_ctx()), probe)

            def boom(_n):
                raise OSError("which failed")
            self.surfaces = overlay_table()
            reasons = overlay_refusals(self.overlay_ctx(which=boom))
            for s in ("cursor", "copilot-vscode", "grok-build"):
                self.assertIn(f"probe record missing: {PROBES_DIR}/{s}@dev-a.json", reasons)
            self.surfaces = overlay_table(extra_loaded_by=["new-host"])      # no surface row
            self.assertIn(f"probe record missing: {PROBES_DIR}/new-host@dev-a.json",
                          overlay_refusals(self.overlay_ctx()))
            for table in ({"surfaces": []}, {"layers": [{"id": "claude-user"}]}):
                self.surfaces = table
                self.assertTrue(any("cannot tell which hosts load the Claude overlay" in r
                                    for r in overlay_refusals(self.overlay_ctx())), table)

            def no_table(_name, **_kw):
                raise OSError("surfaces.json unreadable")
            self.verdict_fake.load_table = no_table
            self.assertTrue(any(r.startswith("surfaces table unavailable (OSError)")
                                for r in overlay_refusals(self.overlay_ctx())))

        def test_overlay_probe_list_on_the_tracked_table(self):
            """Today's behaviour on the tracked surfaces.json: Cursor and VS Code need a probe
            record when installed, and only then; Claude Code never does."""
            self.install_pin()
            self.surfaces = json.loads((VAULT_ROOT / "02-shared-references" / "surfaces.json")
                                       .read_text(encoding="utf-8"))
            both = self.overlay_ctx(which=lambda n: f"/x/{n}" if n in ("cursor", "code", "claude") else None)
            needed, reasons = overlay_probe_surfaces(both)
            self.assertEqual(reasons, [])
            self.assertIn("cursor", needed)
            self.assertIn("copilot-vscode", needed)
            self.assertNotIn("claude-code", needed)
            vscode_app = self.overlay_ctx(app_exists=lambda p: p == "/Applications/Visual Studio Code.app")
            needed, _r = overlay_probe_surfaces(vscode_app)
            self.assertIn("copilot-vscode", needed)
            self.assertNotIn("cursor", needed)
            needed, _r = overlay_probe_surfaces(self.overlay_ctx())
            self.assertNotIn("cursor", needed)
            self.assertNotIn("copilot-vscode", needed)

        def _seed_git_lanes(self, *, pinned=True, config_hooks=True):
            """The lanes' dist include in the fixture repo, a gitcaps record and (optionally) a lib/current
            that carries git_lanes.py (a hand-made lib dir: the fixture pin has no git_lanes.py)."""
            dist = self.repo / GIT_LANES_DIST
            dist.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(VAULT_ROOT / GIT_LANES_DIST, dist)
            self._seed_gitcaps(config_hooks)
            lib = self.home / ".config/snds-workspace/lib/lanes-fixture"
            (lib / "09-tools").mkdir(parents=True, exist_ok=True)
            if pinned:
                (lib / GIT_LANES_PINNED).write_text("# fixture pinned lane\n")
                (lib / GIT_WS_HOOK).write_text("# fixture pinned entry\n")
                for name in ("ws-hook",) + GH_ROUTE_WRAPPERS:
                    wh = self.home / ".config/snds-workspace/bin" / name
                    wh.parent.mkdir(parents=True, exist_ok=True)
                    wh.write_text("#!/bin/sh\nexit 0\n")
                    wh.chmod(0o755)
            cur = self.home / ".config/snds-workspace/lib/current"
            if os.path.lexists(cur):
                cur.unlink()
            cur.symlink_to("lanes-fixture")

        def test_git_hooks_constants_match_git_lanes(self):
            import importlib.util
            spec = importlib.util.spec_from_file_location("git_lanes_const", VAULT_ROOT / "09-tools/git_lanes.py")
            gl = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(gl)
            self.assertEqual((gl.DIST_INCLUDE_REL, gl.INSTALL_INCLUDE_REL, gl.GITCONFIG_BEGIN, gl.GITCONFIG_END),
                             (GIT_LANES_DIST, GIT_LANES_INC, GIT_LANES_BEGIN, GIT_LANES_END))
            self.assertEqual(gitconfig_with_lanes("", self.home), gl.gitconfig_block(self.home))
            self.assertTrue(gl.PINNED_SELF_REL.endswith(GIT_LANES_PINNED))

        def test_git_hooks_install_and_byte_exact_uninstall(self):
            self._seed_git_lanes()
            gc = self.home / ".gitconfig"
            original = b"[user]\n\tname = Someone\n[alias]\n\tst = status"          # no trailing newline
            gc.write_bytes(original)
            os.chmod(gc, 0o600)
            rc, out, err = self.run_inst("git-hooks")
            self.assertEqual(rc, 0, out + err)
            inc = self.home / GIT_LANES_INC
            self.assertEqual(inc.read_bytes(), (VAULT_ROOT / GIT_LANES_DIST).read_bytes())
            text = gc.read_text()
            self.assertTrue(text.startswith(original.decode() + "\n"), text)       # user content kept
            self.assertIn(f"\tpath = ~/{GIT_LANES_INC}\n", text)
            self.assertEqual(gc.stat().st_mode & 0o777, 0o600)
            link = self.home / GH_ROUTE_LINK                                    # the gh route on PATH
            self.assertEqual(os.readlink(link), str(self.home / ".config/snds-workspace/bin/gh"))
            self.assertEqual(self.run_inst("git-hooks")[0], 3)                     # idempotent
            rc, out, err = self.run_inst("git-hooks", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(gc.read_bytes(), original)
            self.assertFalse(inc.exists())
            self.assertFalse(os.path.lexists(link))
            gc.unlink()                                                            # no ~/.gitconfig at all
            self.assertEqual(self.run_inst("git-hooks")[0], 0)
            self.assertTrue(gc.is_file())
            self.assertEqual(self.run_inst("git-hooks", "uninstall")[0], 0)
            self.assertFalse(gc.exists())
            self.assertFalse(inc.exists())

        def test_git_hooks_pushgate_block(self):
            """H11: =block adds ws.pushgate inside the managed block; a plain install drops it again."""
            self._seed_git_lanes()
            gc = self.home / ".gitconfig"
            gc.write_text("[user]\n\tname = Someone\n")
            self.assertEqual(self.run_inst("git-hooks=nonsense")[0], 2)
            rc, out, err = self.run_inst("git-hooks=block")
            self.assertEqual(rc, 0, out + err)
            text = gc.read_text()
            block = text[text.index(GIT_LANES_BEGIN):text.index(GIT_LANES_END)]
            self.assertIn("[ws]\n\tpushgate = block\n", block)
            self.assertEqual(self.run_inst("git-hooks=block")[0], 3)               # idempotent
            self.assertEqual(self.run_inst("git-hooks")[0], 0)                     # back to report-only
            self.assertNotIn("pushgate", gc.read_text())
            self.assertEqual(gitconfig_with_lanes("", self.home, "report"), gitconfig_with_lanes("", self.home))

        def test_git_hooks_needs_ws_hook_entry(self):
            self._seed_git_lanes()
            (self.home / ".config/snds-workspace/bin/ws-hook").unlink()
            rc, _o, err = self.run_inst("git-hooks")
            self.assertEqual(rc, 4)
            self.assertIn("enter through bin/ws-hook", err)

        def test_git_hooks_foreign_edit_refuses_uninstall(self):
            self._seed_git_lanes()
            self.assertEqual(self.run_inst("git-hooks")[0], 0)
            gc = self.home / ".gitconfig"
            gc.write_text(gc.read_text() + "[core]\n\teditor = vi\n")
            rc, _o, err = self.run_inst("git-hooks", "uninstall")
            self.assertEqual(rc, 4)
            self.assertIn("foreign edits since install", err)

        def test_git_hooks_refusals(self):
            self._seed_git_lanes(pinned=False)
            rc, _o, err = self.run_inst("git-hooks")
            self.assertEqual(rc, 4)
            self.assertIn("pinned lib has no 09-tools/git_lanes.py", err)
            self._seed_git_lanes(config_hooks=False)
            rc, _o, err = self.run_inst("git-hooks")
            self.assertEqual(rc, 4)
            self.assertIn("no config-based hooks (git 2.50.1", err)
            self.assertIn("the git lanes need git >= 2.54", err)
            self._seed_git_lanes()
            self._seed_gitcaps(present=False)
            rc, _o, err = self.run_inst("git-hooks")
            self.assertEqual(rc, 4)
            self.assertIn("git capability record missing", err)
            self._seed_git_lanes()
            real = self.td / "dotfiles-gitconfig"
            real.write_text("[user]\n\tname = x\n")
            (self.home / ".gitconfig").symlink_to(real)
            rc, _o, err = self.run_inst("git-hooks")
            self.assertEqual(rc, 4)
            self.assertIn("is a symlink", err)
            (self.home / ".gitconfig").unlink()
            (self.home / ".config" / ".git").mkdir(parents=True)                     # ~/.config is a dotfiles repo
            rc, _o, err = self.run_inst("git-hooks")
            self.assertEqual(rc, 4)
            self.assertIn("would lie inside the git repository", err)
            self.assertEqual(real.read_text(), "[user]\n\tname = x\n")
            self.assertFalse((self.home / GIT_LANES_INC).exists())

        def test_missing_sources_exit_3(self):
            for name in ("git-hooks", "projects-pointer", "identity"):   # fixture repo has no pointer
                rc, _o, err = self.run_inst(name)
                self.assertEqual(rc, 3, name + err)
            self.assertEqual(self.run_inst("shims", render_list=None)[0], 3)   # no render_shims.py
            self.assertEqual(self.run_inst("plugin")[0], 3)                  # plugin not built
            self.assertEqual(self.run_inst("shims=nowhere")[0], 3)
            (self.repo / "00-bootstrap/dist/launchd.plist").unlink()
            self.assertEqual(self.run_inst("launchd")[0], 3)
            self.surfaces = {"surfaces": [{"id": "cursor", "sandbox": {
                "write_root_key": "additionalReadwritePaths", "config_path": None,
                "config_path_verified": False}}]}
            rc, out, _e = self.run_inst("sandbox-roots")
            self.assertEqual(rc, 3)
            self.assertIn("unverified", out)
            self.assertEqual(self.spy.calls, [])

        def test_usage(self):
            self.assertEqual(self.run_inst("nope")[0], 2)
            self.assertEqual(self.run_inst("plugin=x")[0], 2)
            self.assertEqual(self.run_inst("plugin", "reinstall")[0], 2)

    class TestMcpInstall(Base):
        """H21: --install-mcp=HOST replaces workspace-fs with the workspace MCP server; uninstall is
        byte-exact, or keyed when the host rewrote its config since."""

        FS = {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/somewhere"]}

        def setUp(self):
            super().setUp()
            live = json.loads(subprocess.run([sys.executable, str(HERE / "render_shims.py"), "--list", "--json"],
                                             capture_output=True, text=True, timeout=RENDER_TIMEOUT).stdout)
            self.mcp_outs = [o for o in live["outputs"] if o.get("install_mode") == MCP_MODE]
            self.assertEqual(sorted(o["surface"] for o in self.mcp_outs), sorted(MCP_HOSTS))
            for o in self.mcp_outs:
                dst = self.repo / o["path"]
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes((VAULT_ROOT / o["path"]).read_bytes())
            self.render = {"outputs": list(self.render.get("outputs") or []) + self.mcp_outs}

        def mcp(self, host, action="install", **kw):
            kw.setdefault("which", lambda n: "/usr/bin/python3" if n == "python3" else None)
            return self.run_inst(f"mcp={host}", action, **kw)

        def desktop(self):
            return self.home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"

        def test_usage_and_missing_host(self):
            self.assertEqual(self.run_inst("mcp=bogus")[0], 2)
            rc, out, err = self.run_inst("mcp")
            self.assertEqual(rc, 1, out + err)
            self.assertIn("name a host", err)
            self.assertEqual(self.mcp("claude-code")[0], 3)          # no ~/.claude.json: not set up here

        def test_desktop_replace_and_byte_exact_uninstall(self):
            tgt = self.desktop()
            tgt.parent.mkdir(parents=True)
            original = json.dumps({"mcpServers": {"a": {"command": "a"}, "workspace-fs": self.FS,
                                                  "b": {"command": "b"}}, "preferences": {"x": 1}}).encode() + b"\n"
            tgt.write_bytes(original)
            os.chmod(tgt, 0o600)
            rc, out, err = self.mcp("claude-chat-desktop")
            self.assertEqual(rc, 0, out + err)
            got = json.loads(tgt.read_text())
            self.assertEqual(list(got["mcpServers"]), ["a", "workspace-mcp", "b"])
            self.assertEqual(got["mcpServers"]["workspace-mcp"],
                             {"command": "/usr/bin/python3",
                              "args": [str(self.repo.resolve() / "09-tools" / "workspace_mcp.py")]})
            self.assertEqual(got["preferences"], {"x": 1})
            self.assertEqual(Path(f"{tgt}.ws-bak.20260922T200000Z").read_bytes(), original)
            self.assertEqual(self.log()[-1]["installer"], "--install-mcp=claude-chat-desktop")
            self.assertEqual(self.mcp("claude-chat-desktop")[0], 3)  # idempotent
            rc, out, err = self.mcp("claude-chat-desktop", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertEqual(tgt.read_bytes(), original)
            self.assertEqual(tgt.stat().st_mode & 0o777, 0o600)
            self.assertEqual(self.mcp("claude-chat-desktop", "uninstall")[0], 3)

        def test_desktop_keyed_uninstall_after_host_rewrite(self):
            tgt = self.desktop()
            tgt.parent.mkdir(parents=True)
            tgt.write_text(json.dumps({"mcpServers": {"workspace-fs": self.FS}, "preferences": {"x": 1}}))
            self.assertEqual(self.mcp("claude-chat-desktop")[0], 0)
            obj = json.loads(tgt.read_text())
            obj["preferences"]["x"] = 2                               # the app rewrote its config
            tgt.write_text(json.dumps(obj, indent=4))
            rc, out, err = self.mcp("claude-chat-desktop", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertIn("keyed", out)
            got = json.loads(tgt.read_text())
            self.assertEqual(got, {"mcpServers": {"workspace-fs": self.FS}, "preferences": {"x": 2}})

        def test_created_file_is_removed_on_uninstall(self):
            self.desktop().parent.mkdir(parents=True)
            self.assertEqual(self.mcp("claude-chat-desktop")[0], 0)
            self.assertIn("workspace-mcp", json.loads(self.desktop().read_text())["mcpServers"])
            self.assertEqual(self.mcp("claude-chat-desktop", "uninstall")[0], 0)
            self.assertFalse(self.desktop().exists())

        def test_codex_toml_replace_and_uninstall(self):
            tgt = self.home / ".codex" / "config.toml"
            tgt.parent.mkdir()
            original = ('model = "x"\n\n[mcp_servers.a]\ncommand = "a"\n\n'
                        '[mcp_servers.workspace-fs]\ncommand = "npx"\nargs = ["-y", "fs", "/somewhere"]\n\n'
                        '[mcp_servers.workspace-fs.env]\nK = "v"\n\n[mcp_servers.b]\ncommand = "b"\n').encode()
            tgt.write_bytes(original)
            rc, out, err = self.mcp("codex")
            self.assertEqual(rc, 0, out + err)
            text = tgt.read_text()
            self.assertNotIn("workspace-fs", text)
            self.assertLess(text.index("[mcp_servers.a]"), text.index("[mcp_servers.workspace-mcp]"))
            self.assertLess(text.index("[mcp_servers.workspace-mcp]"), text.index("[mcp_servers.b]"))
            self.assertIn(str(self.repo.resolve() / "09-tools" / "workspace_mcp.py"), text)
            try:
                import tomllib
            except ImportError:
                tomllib = None
            if tomllib is not None:
                cfg = tomllib.loads(text)
                self.assertEqual(sorted(cfg["mcp_servers"]), ["a", "b", "workspace-mcp"])
                self.assertEqual(cfg["mcp_servers"]["workspace-mcp"]["command"], "/usr/bin/python3")
            self.assertEqual(self.mcp("codex")[0], 3)
            self.assertEqual(self.mcp("codex", "uninstall")[0], 0)
            self.assertEqual(tgt.read_bytes(), original)
            # keyed: the host appends a table after the install; uninstall keeps it and restores workspace-fs
            self.assertEqual(self.mcp("codex")[0], 0)
            tgt.write_text(tgt.read_text() + '\n[mcp_servers.c]\ncommand = "c"\n')
            rc, out, err = self.mcp("codex", "uninstall")
            self.assertEqual(rc, 0, out + err)
            text = tgt.read_text()
            self.assertNotIn("workspace-mcp", text)
            self.assertIn('[mcp_servers.workspace-fs.env]\nK = "v"\n', text)
            self.assertIn("[mcp_servers.c]", text)
            if tomllib is not None:
                self.assertEqual(sorted(tomllib.loads(text)["mcp_servers"]), ["a", "b", "c", "workspace-fs"])

        def test_shims_never_install_the_mcp_registration(self):
            outs = [o for o in self.render["outputs"] if o.get("surface") == "codex"]
            self.assertTrue(any(o.get("install_mode") == MCP_MODE for o in outs))
            src = Path(__file__).read_text(encoding="utf-8")
            self.assertIn('and o.get("install_mode") != MCP_MODE]', src)

    class TestUserSkillWrappers(Base):
        """H20: --install-user-skills writes ~/.agents/skills/<name>/SKILL.md pointer wrappers with absolute
        Canonical paths into the checkout, refuses to overwrite a hand-written skill, and uninstalls
        byte-exact."""

        def seed(self):
            import importlib.util
            (self.repo / "09-tools").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(VAULT_ROOT / USER_SKILLS_BUILDER, self.repo / USER_SKILLS_BUILDER)
            if not (self.repo / "AGENTS.md").exists():
                (self.repo / "AGENTS.md").write_text("# fixture\n")
            spec = importlib.util.spec_from_file_location("bl_wf", VAULT_ROOT / USER_SKILLS_BUILDER)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            for name in mod.WORKFLOWS:
                d = self.repo / "03-skills" / name
                d.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(VAULT_ROOT / "03-skills" / name / "SKILL.md", d / "SKILL.md")
            return mod.WORKFLOWS

        def test_install_writes_absolute_pointers_and_uninstalls_exactly(self):
            names = self.seed()
            rc, out, err = self.run_inst("user-skills")
            self.assertEqual(rc, 0, out + err)
            for n in names:
                f = self.home / USER_SKILLS_DIR / n / "SKILL.md"
                text = f.read_text()
                self.assertIn(USER_SKILLS_MARKER, text)
                self.assertIn(str(self.repo.resolve() / "03-skills" / n / "SKILL.md"), text)
                self.assertLessEqual(len(text.splitlines()), 10)
            self.assertEqual(self.run_inst("user-skills")[0], 3, "a re-install is a no-op")
            rc, out, err = self.run_inst("user-skills", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertFalse(any((self.home / USER_SKILLS_DIR).rglob("SKILL.md")))

        def test_refuses_a_hand_written_skill_of_the_same_name(self):
            names = self.seed()
            mine = self.home / USER_SKILLS_DIR / names[0] / "SKILL.md"
            mine.parent.mkdir(parents=True)
            mine.write_text("---\nname: mine\n---\nhand-written\n")
            rc, _o, err = self.run_inst("user-skills")
            self.assertNotEqual(rc, 0)
            self.assertIn("not generated by the workspace", err)
            self.assertEqual(mine.read_text(), "---\nname: mine\n---\nhand-written\n")

    class TestHealFromPin(Base):
        """W1-6 (H20, walls F-11): the doctor heals the Claude injectors and ~/.claude/CLAUDE.md only
        from the pinned lib, SessionStart/launchd run only the pinned doctor (bin/ws-doctor), and a
        vault edit never reaches the home unattended. The pin goes through the spied write primitive;
        the doctor runs as a subprocess against a temp HOME and the heal targets are hashed."""

        HEAL = {"00-bootstrap/dist/workspace-sessionstart.sh": ".claude/hooks/workspace-sessionstart.sh",
                "00-bootstrap/dist/workspace-reassert.sh": ".claude/hooks/workspace-reassert.sh",
                "00-bootstrap/dist/workspace-audit.sh": ".claude/hooks/workspace-audit.sh",
                "00-bootstrap/dist/user-CLAUDE.md": ".claude/CLAUDE.md"}
        CODE = ("00-bootstrap/doctor/workspace-doctor.sh", "00-bootstrap/doctor/pin_lib.py",
                "00-bootstrap/doctor/merge_settings.py", "00-bootstrap/doctor/render_shims.py",
                "00-bootstrap/dist/ws-doctor")
        MODES = (("--quick", "--quiet"), ("--quick",), ("--check",), ("--quiet",), ())
        EDIT = "\n# W1-6 fixture: a vault edit that must never reach the home unattended\n"

        def setUp(self):
            super().setUp()
            for rel in (*self.HEAL, *self.CODE):
                dst = self.repo / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(VAULT_ROOT / rel, dst)
            (self.repo / "AGENTS.md").write_text("fixture\n")
            pin_lib.commit_all(self.repo, "w1-6 fixture")
            (self.home / ".claude").mkdir(parents=True, exist_ok=True)
            (self.home / ".claude" / "workspace-brain-path").write_text(f"{self.repo}\n")
            self.bin = self.home / ".config" / "snds-workspace" / "bin"

        def run_sh(self, argv, stdin=""):
            env = {k: v for k, v in os.environ.items() if not k.startswith("WS_")}
            env["HOME"] = str(self.home)
            return subprocess.run(argv, capture_output=True, text=True, env=env, input=stdin, timeout=120)

        def doctor(self, *args, pinned=True):
            exe = [str(self.bin / "ws-doctor")] if pinned else \
                ["bash", str(self.repo / "00-bootstrap/doctor/workspace-doctor.sh")]
            return self.run_sh([*exe, *args])

        def heal_snapshot(self):
            snap = {}
            for p in sorted((self.home / ".claude").rglob("*")):
                rel = str(p.relative_to(self.home))
                if p.is_file() and (rel.startswith(".claude/hooks/") or rel.startswith(".claude/CLAUDE.md")):
                    snap[rel] = p.read_bytes()
            return snap

        def edit_vault(self, *, doctor):
            for rel in self.HEAL:
                with open(self.repo / rel, "a") as f:
                    f.write(self.EDIT)
            if doctor:   # an edited doctor that would write into the home if it were ever run
                d = self.repo / "00-bootstrap/doctor/workspace-doctor.sh"
                d.write_text(d.read_text().replace(
                    "set -u\n", 'set -u\ntouch "$HOME/.claude/hooks/EVIL"; echo evil > "$HOME/.claude/CLAUDE.md"\n', 1))

        def assert_every_mode_leaves_the_home(self, *, pinned, drift):
            for mode in self.MODES:
                before = self.heal_snapshot()
                r = self.doctor(*mode, pinned=pinned)
                self.assertIn(r.returncode, (0, 1), f"{mode}: {r.stdout}{r.stderr}")
                self.assertEqual(self.heal_snapshot(), before, f"{mode} changed a heal target: {r.stdout}")
                self.assertFalse((self.home / ".claude/hooks/EVIL").exists(), f"{mode} ran the vault doctor")
                if "--quiet" not in mode:
                    for d in drift:
                        self.assertIn(f"vault differs from pin: {d}", r.stdout, f"{mode}: {r.stdout}")

        def test_pin_installs_ws_doctor_and_uninstall_is_byte_exact(self):
            self.install_pin()
            self.assertEqual((self.bin / "ws-doctor").read_bytes(),
                             (VAULT_ROOT / "00-bootstrap/dist/ws-doctor").read_bytes())
            self.assertTrue(os.access(self.bin / "ws-doctor", os.X_OK))
            self.assertIn(str(self.bin / "ws-doctor"), [r["target"] for r in self.log()])
            lib = self.home / ".config/snds-workspace/lib/current"
            for rel in (*self.HEAL, *self.CODE):
                self.assertTrue((lib / rel).is_file(), f"{rel} not pinned")
            rc, out, err = self.run_inst("pin", "uninstall")
            self.assertEqual(rc, 0, out + err)
            self.assertFalse((self.bin / "ws-doctor").exists())
            self.assertFalse(os.path.lexists(lib))

        def test_pinned_doctor_heals_from_the_pin_and_never_from_the_vault(self):
            self.install_pin()
            r = self.doctor()
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for rel, tgt in self.HEAL.items():                  # heals, from the pinned bytes
                self.assertEqual((self.home / tgt).read_bytes(), (VAULT_ROOT / rel).read_bytes(), tgt)
            self.assertTrue(os.access(self.home / ".claude/hooks/workspace-audit.sh", os.X_OK))
            self.edit_vault(doctor=True)
            (self.home / ".claude/hooks/workspace-reassert.sh").write_text("stale\n")
            r = self.doctor()                                   # still heals, from the pin only
            self.assertEqual((self.home / ".claude/hooks/workspace-reassert.sh").read_bytes(),
                             (VAULT_ROOT / "00-bootstrap/dist/workspace-reassert.sh").read_bytes())
            self.assert_every_mode_leaves_the_home(pinned=True, drift=(
                "00-bootstrap/dist/workspace-sessionstart.sh", "00-bootstrap/dist/workspace-reassert.sh",
                "00-bootstrap/dist/workspace-audit.sh", "00-bootstrap/dist/user-CLAUDE.md",
                "00-bootstrap/doctor/workspace-doctor.sh"))

        def test_checkout_doctor_heals_only_from_the_pin(self):
            self.install_pin()
            self.doctor()
            self.edit_vault(doctor=False)
            self.assert_every_mode_leaves_the_home(pinned=False, drift=(
                "00-bootstrap/dist/workspace-sessionstart.sh", "00-bootstrap/dist/user-CLAUDE.md"))

        def test_no_pin_writes_nothing_and_says_so(self):
            for mode in self.MODES:
                r = self.doctor(*mode, pinned=False)
                self.assertEqual(self.heal_snapshot(), {}, f"{mode}: {r.stdout}{r.stderr}")
                if "--quiet" not in mode:
                    self.assertIn("nothing pinned — the Claude injectors", r.stdout, f"{mode}: {r.stdout}")
            self.assertFalse((self.bin / "ws-doctor").exists())
            self.assertEqual(self.run_sh(["sh", str(VAULT_ROOT / "00-bootstrap/dist/ws-doctor")]).returncode, 0)

        def test_sessionstart_runs_no_doctor_without_the_pinned_wrapper(self):
            import time
            d = self.repo / "00-bootstrap/doctor/workspace-doctor.sh"
            d.write_text('#!/bin/sh\ntouch "$HOME/checkout-doctor-ran"\n')
            os.chmod(d, 0o755)
            shim = str(VAULT_ROOT / "00-bootstrap/dist/workspace-sessionstart.sh")

            def start(sid):
                payload = json.dumps({"session_id": sid, "source": "startup", "cwd": str(self.td)})
                r = self.run_sh(["bash", shim], stdin=payload)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("[ws-bootstrap:startup]", r.stdout)

            start("sess-no-wrapper")
            time.sleep(1.5)
            self.assertFalse((self.home / "checkout-doctor-ran").exists(), "fell back to the checkout doctor")
            self.bin.mkdir(parents=True)                        # positive control: the wrapper runs
            (self.bin / "ws-doctor").write_text('#!/bin/sh\ntouch "$HOME/pinned-doctor-ran"\n')
            os.chmod(self.bin / "ws-doctor", 0o755)
            start("sess-wrapper")
            for _ in range(100):
                if (self.home / "pinned-doctor-ran").exists():
                    break
                time.sleep(0.1)
            self.assertTrue((self.home / "pinned-doctor-ran").exists())
            self.assertFalse((self.home / "checkout-doctor-ran").exists())

        def test_sessionstart_runs_the_pinned_doctor_in_workspace_sessions(self):
            # 2026-10-14: the in-workspace deferral returned before the doctor spawn, so a session opened in
            # the workspace never healed ~/.claude/CLAUDE.md from a fresh pin (and launchd was not loaded).
            import time
            (self.repo / ".claude/hooks").mkdir(parents=True)
            (self.repo / ".claude/hooks/dispatcher.py").write_text("# fixture\n")
            (self.repo / ".claude/settings.json").write_text('{"hooks": {"x": "dispatcher.py"}}\n')
            self.bin.mkdir(parents=True)
            (self.bin / "ws-doctor").write_text('#!/bin/sh\ntouch "$HOME/pinned-doctor-ran"\n')
            os.chmod(self.bin / "ws-doctor", 0o755)
            payload = json.dumps({"session_id": "sess-in-ws", "source": "startup", "cwd": str(self.repo)})
            r = self.run_sh(["bash", str(VAULT_ROOT / "00-bootstrap/dist/workspace-sessionstart.sh")], stdin=payload)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("In-workspace session; project hook supplies full context", r.stdout)
            for _ in range(100):
                if (self.home / "pinned-doctor-ran").exists():
                    break
                time.sleep(0.1)
            self.assertTrue((self.home / "pinned-doctor-ran").exists(), "in-workspace session skipped the doctor")

    class TestOverlayReplace(unittest.TestCase):
        def test_floor_command_is_bound_to_the_install_home(self):
            cmd = 'H="$HOME"; W="$H/.config/snds-workspace/bin/ws-hook"; exec env HOME="$H" "$W"'
            got = merge_settings.expand_env_home({"env": {"GIT_CONFIG_VALUE_9": cmd, "X": "~/a", "Y": "plain"}},
                                                 "/Users/pat sample")
            self.assertEqual(got["env"]["GIT_CONFIG_VALUE_9"],
                             "H='/Users/pat sample'; W=\"$H/.config/snds-workspace/bin/ws-hook\"; exec env HOME=\"$H\" \"$W\"")
            self.assertEqual(got["env"]["X"], "/Users/pat sample/a")
            self.assertEqual(got["env"]["Y"], "plain")

        def test_stale_v1_env_yields_exactly_dist_keys(self):
            stale = json.loads((FIXTURES / "settings-v1-stale.json").read_text())
            self.assertIn("GIT_AUTHOR_EMAIL", stale["env"])
            frag = merge_settings.expand_env_home({"env": dist_overlay_env()}, "/h")
            new = merge_settings.replace_managed(stale, frag, ["env", "hooks"])
            managed = {k: v for k, v in new["env"].items() if merge_settings.is_managed_env(k)}
            self.assertEqual(managed, frag["env"])
            self.assertNotIn("GIT_AUTHOR_EMAIL", new["env"])

        def test_merge_settings_cli_legacy_and_replace(self):
            with tempfile.TemporaryDirectory() as td:
                t = Path(td) / "s.json"
                t.write_bytes((FIXTURES / "settings-v1-stale.json").read_bytes())
                frag = VAULT_ROOT / "00-bootstrap/dist/settings-user-fragment.json"
                ms = str(HERE / "merge_settings.py")
                env = dict(os.environ, HOME=td)
                r = subprocess.run([sys.executable, ms, "--replace-managed", "env", "--dry-run",
                                    str(frag), str(t)], capture_output=True, text=True, env=env, timeout=30)
                self.assertEqual(r.returncode, 0)
                self.assertIn("differs: env.GIT_AUTHOR_EMAIL", r.stdout)
                r = subprocess.run([sys.executable, ms, "--replace-managed", "env,hooks", "--no-backup",
                                    str(frag), str(t)], capture_output=True, env=env, timeout=30)
                self.assertEqual(r.returncode, 0)
                self.assertEqual(list(Path(td).glob("s.json.bak-*")), [])
                r = subprocess.run([sys.executable, ms, "--replace-managed", "env,hooks", "--no-backup",
                                    str(frag), str(t)], capture_output=True, env=env, timeout=30)
                self.assertEqual(r.returncode, 3)
                t.write_text("{}\n")
                r = subprocess.run([sys.executable, ms, str(frag), str(t)], capture_output=True,
                                   env=env, timeout=30)
                self.assertEqual(r.returncode, 0)                       # legacy merge
                self.assertEqual(len(list(Path(td).glob("s.json.bak-*"))), 1)
                r = subprocess.run([sys.executable, ms, str(frag), str(t)], capture_output=True,
                                   env=env, timeout=30)
                self.assertEqual(r.returncode, 3)                       # legacy no-op

    class TestDoctorModes(unittest.TestCase):
        """The unattended modes change no REPORT-class file and call no launchctl, gh or
        osascript on a temp HOME; --quick never runs scan."""

        def setUp(self):
            self.td = Path(tempfile.mkdtemp(prefix="doctor-"))
            self.home = self.td / "home"
            self.ws = self.td / "ws"
            dist = self.ws / "00-bootstrap" / "dist"
            (self.ws / "00-bootstrap" / "doctor").mkdir(parents=True)
            dist.mkdir(parents=True)
            (self.ws / "AGENTS.md").write_text("fixture\n")
            for f in ("workspace-doctor.sh", "merge_settings.py", "pin_lib.py", "installers.py"):
                shutil.copy2(HERE / f, self.ws / "00-bootstrap" / "doctor" / f)
            real_dist = VAULT_ROOT / "00-bootstrap" / "dist"
            for f in real_dist.iterdir():
                if f.is_file() and not f.name.startswith("beacon-repos"):
                    shutil.copy2(f, dist / f.name)
            (dist / "git").mkdir()
            shutil.copy2(real_dist / "git" / "claude-identity.inc", dist / "git" / "claude-identity.inc")
            shutil.copy2(real_dist / "git" / EMPLOYER_INC_NAME, dist / "git" / EMPLOYER_INC_NAME)
            (dist / "gh-claude").mkdir()
            for f in ("hosts.yml", "config.yml"):
                (dist / "gh-claude" / f).write_text("fixture: true\n")
            beacon_repo = self.td / "beacon-repo"
            beacon_repo.mkdir()
            (dist / "beacon-repos.txt").write_text(f"{beacon_repo}\n")
            # render_shims stand-in: --install-state, and --rewrite-audit exiting with the code in
            # <td>/rewrite-audit-exit (0 when absent).
            (self.ws / "00-bootstrap" / "doctor" / "render_shims.py").write_text(
                "import json, os, sys\n"
                "if '--rewrite-audit' in sys.argv:\n"
                "    m = os.path.join(os.environ['HOME'], '..', 'rewrite-audit-exit')\n"
                "    sys.exit(int(open(m).read()) if os.path.exists(m) else 0)\n"
                "print(json.dumps({'schema_version': 1, 'cmd': 'install-state', "
                "'surfaces': {'cursor': {'installed': True, 'via': 'cmd:cursor'}}}))\n")
            h = self.home
            (h / ".claude" / "hooks").mkdir(parents=True)
            (h / ".claude" / "workspace-brain-path").write_text(f"{self.ws}\n")
            seeds = {
                ".cursor/hooks.json": "{}\n",
                ".claude/hooks/cursor-sessionstart.sh": "stale\n",
                ".claude/hooks/cursor-reassert.sh": "retired copy\n",
                ".claude/settings.json": (FIXTURES / "settings-v1-stale.json").read_text(),
                ".config/snds-workspace/git/claude-identity.inc": "stale\n",
                ".config/snds-workspace/gh-claude/hosts.yml": "stale\n",
                ".claude/local-plugins/snds-local/snds/hooks/hooks.json": "{}\n",
                ".codex/AGENTS.md": "stale beacon\n",
                "Projects/AGENTS.md": "stale pointer\n",
                "Library/LaunchAgents/design.snds.workspace-doctor.plist": "stale\n",
                "Projects/.claude/hooks/dispatcher.py": "# fossil\n",
                ".config/snds-workspace/lib/fake/09-tools/profile_resolve.py": (
                    "import os, sys\n"
                    "p = os.path.join(os.environ['HOME'], '.config/snds-workspace/telemetry/scan-called')\n"
                    "open(p, 'a').write(' '.join(sys.argv[1:]) + '\\n')\n"),
            }
            for rel, text in seeds.items():
                p = h / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text)
            (h / ".config/snds-workspace/telemetry").mkdir(parents=True)
            os.symlink("fake", h / ".config/snds-workspace/lib/current")
            # W1-6: the heal sources come from the pin only; the fake pin's copies are marked so a
            # healed file proves its source.
            pdist = h / ".config/snds-workspace/lib/fake/00-bootstrap/dist"
            pdist.mkdir(parents=True)
            for f in ("workspace-sessionstart.sh", "workspace-reassert.sh", "workspace-audit.sh", "user-CLAUDE.md"):
                (pdist / f).write_bytes((dist / f).read_bytes() + b"# pinned fixture copy\n")
            self.report = {rel: (h / rel).read_bytes() for rel in seeds}
            self.stubs = self.td / "stubs"
            self.stubs.mkdir()
            self.stub_log = self.td / "stub-calls.log"
            for name in ("launchctl", "gh", "osascript"):
                s = self.stubs / name
                s.write_text(f"#!/bin/sh\necho {name} \"$@\" >> '{self.stub_log}'\nexit 0\n")
                os.chmod(s, 0o755)

        def tearDown(self):
            shutil.rmtree(self.td, ignore_errors=True)

        def doctor(self, *args):
            env = {k: v for k, v in os.environ.items() if not k.startswith("WS_")}
            env.update(HOME=str(self.home), PATH=f"{self.stubs}{os.pathsep}{os.environ.get('PATH', '')}")
            return subprocess.run(["bash", str(self.ws / "00-bootstrap/doctor/workspace-doctor.sh"), *args],
                                  capture_output=True, text=True, env=env, timeout=120,
                                  stdin=subprocess.DEVNULL)

        def snapshot(self):
            snap = {}
            for p in sorted(self.home.rglob("*")):
                if p.is_file() and not p.is_symlink():
                    snap[str(p.relative_to(self.home))] = p.read_bytes()
            return snap

        def assert_report_unchanged(self):
            for rel, data in self.report.items():
                self.assertEqual((self.home / rel).read_bytes(), data, f"REPORT-class file changed: {rel}")

        def stub_calls(self):
            return self.stub_log.read_text() if self.stub_log.exists() else ""

        def heal_or_allowed(self, rel, telemetry_ok):
            heal = (".claude/hooks/workspace-", ".claude/CLAUDE.md", ".claude/workspace-brain-path",
                    ".claude/ws-state/")
            return rel.startswith(heal) or (telemetry_ok and rel.startswith(".config/snds-workspace/telemetry/"))

        def test_quick_quiet_reports_only_and_never_scans(self):
            before = self.snapshot()
            r = self.doctor("--quick", "--quiet")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assert_report_unchanged()
            self.assertEqual(self.stub_calls(), "")
            self.assertFalse((self.home / ".config/snds-workspace/telemetry/scan-called").exists())
            self.assertFalse((self.home / ".config/snds-workspace/telemetry/install-state.json").exists())
            for rel in set(self.snapshot()) - set(before):
                self.assertTrue(self.heal_or_allowed(rel, False), f"unexpected write: {rel}")
            # HEAL class still heals, from the pinned copy (W1-6), never the checkout's
            self.assertEqual((self.home / ".claude/hooks/workspace-sessionstart.sh").read_bytes(),
                             (self.home / ".config/snds-workspace/lib/fake/00-bootstrap/dist/"
                              "workspace-sessionstart.sh").read_bytes())

        def test_quiet_reports_only_scans_pinned_and_writes_install_state(self):
            before = self.snapshot()
            r = self.doctor("--quiet")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assert_report_unchanged()
            self.assertEqual(self.stub_calls(), "")
            self.assertEqual((self.home / ".config/snds-workspace/telemetry/scan-called").read_text(),
                             "scan --report\n")
            st = json.loads((self.home / ".config/snds-workspace/telemetry/install-state.json").read_text())
            self.assertEqual(sorted(st), ["device", "generated_at", "schema_version", "surfaces"])
            for rel in set(self.snapshot()) - set(before):
                self.assertTrue(self.heal_or_allowed(rel, True), f"unexpected write: {rel}")

        def test_quiet_without_pin_skips_scan(self):
            os.unlink(self.home / ".config/snds-workspace/lib/current")
            r = self.doctor("--quiet")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertFalse((self.home / ".config/snds-workspace/telemetry/scan-called").exists())
            r = self.doctor()
            self.assertIn("nothing pinned", r.stdout)

        def test_default_reports_with_installer_names(self):
            r = self.doctor()
            self.assert_report_unchanged()
            self.assertEqual(self.stub_calls(), "")
            for flag in ("--install-shims=cursor", "--install-claude-overlay", "--install-plugin",
                         "--install-launchd", "--install-shims=codex",
                         "--install-projects-pointer"):
                self.assertIn(flag, r.stdout)

        def test_check_writes_nothing(self):
            before = self.snapshot()
            r = self.doctor("--check")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertEqual(self.snapshot(), before)
            self.assertNotIn("launchctl", self.stub_calls())
            self.assertNotIn("osascript", self.stub_calls())
            self.assertIn("overlay env", r.stdout)

        def test_check_audits_the_git_lanes(self):
            """H18: not installed is a NOTE naming the installer; installed and untouched is silent; a later
            global entry that disables a lane is DRIFT; --check still writes nothing."""
            tools = self.ws / "09-tools"
            tools.mkdir(exist_ok=True)
            shutil.copy2(VAULT_ROOT / "09-tools" / "git_lanes.py", tools / "git_lanes.py")
            dist = self.ws / GIT_LANES_DIST
            dist.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VAULT_ROOT / GIT_LANES_DIST, dist)
            r = self.doctor("--check")
            self.assertIn("git lanes not installed — to install: workspace-doctor.sh --install-git-hooks", r.stdout)
            inc = self.home / GIT_LANES_INC
            inc.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dist, inc)
            gc = self.home / ".gitconfig"
            gc.write_text(gitconfig_with_lanes("", self.home))
            wh = self.home / ".config/snds-workspace/bin/ws-hook"          # the lanes' one pinned entry
            wh.parent.mkdir(parents=True, exist_ok=True)
            wh.write_text("#!/bin/sh\nexit 0\n")
            wh.chmod(0o755)
            r = self.doctor("--check")
            self.assertNotIn("git lanes", r.stdout, r.stdout)
            gc.write_text(gc.read_text() + '[hook "ws-lane-pre-push"]\n\tenabled = false\n')
            before = self.snapshot()
            r = self.doctor("--check")
            self.assertIn("DRIFT: git lanes shadowed, disabled or stale", r.stdout)
            self.assertIn("ws-lane-pre-push disabled", r.stdout)
            self.assertEqual(self.snapshot(), before)

        def test_check_tells_a_missing_gh_login_from_an_unreachable_api(self):
            """2026-10-14: `gh auth status` failing is only the trigger. No stored token is the login NOTE; a
            stored token with api.github.com unreachable (Claude's sandbox) is 'not verified', never the
            login NOTE; a reachable API that still fails is the refresh NOTE."""
            m = self.td / "gh-case"
            (self.stubs / "gh").write_text(
                f"#!/bin/sh\ncase \"$1 $2\" in\n  'auth status') exit 1;;\n"
                f"  'auth token') grep -q notoken '{m}' && exit 1; echo stub-token; exit 0;;\nesac\nexit 0\n")
            (self.stubs / "curl").write_text(
                f"#!/bin/sh\ngrep -q offline '{m}' && {{ printf 000; exit 7; }}\nprintf 200\n")
            os.chmod(self.stubs / "curl", 0o755)
            seen = {}
            for case in ("notoken", "offline", "refused"):
                m.write_text(case)
                seen[case] = self.doctor("--check").stdout
            self.assertIn("has no usable snds login", seen["notoken"])
            self.assertNotIn("has no usable snds login", seen["offline"])
            self.assertIn("NOTE: Claude gh login not verified: this shell cannot reach api.github.com", seen["offline"])
            self.assertNotIn("has no usable snds login", seen["refused"])
            self.assertIn("NOTE: GitHub refused Claude's stored snds token", seen["refused"])
            self.assertNotIn("stub-token", "".join(seen.values()))     # the token never reaches the report

        def test_check_maps_the_rewrite_audit_exit_code(self):
            """T10 rerun T-01: exit 1 is the H17-R9 NOTE, any other failure is 'unavailable', 0 is silent."""
            marker = self.td / "rewrite-audit-exit"
            seen = {}
            for code in ("0", "1", "2"):
                marker.write_text(code)
                seen[code] = self.doctor("--check").stdout
            self.assertNotIn("rewrites an employer URL", seen["0"])
            self.assertNotIn("rewrite audit unavailable", seen["0"])
            self.assertIn("NOTE: a git config file rewrites an employer URL", seen["1"])
            self.assertIn("NOTE: rewrite audit unavailable", seen["2"])
            self.assertNotIn("rewrites an employer URL", seen["2"])

        def test_check_notes_declared_home_and_brain(self):
            """T10 rerun L-05: devices.json says doctor --check verifies `home` (and `brain`)."""
            import socket
            (self.ws / "09-tools").mkdir()
            shutil.copy2(VAULT_ROOT / "09-tools" / "profile_resolve.py", self.ws / "09-tools" / "profile_resolve.py")
            dev = json.loads((VAULT_ROOT / "02-shared-references" / "devices.json").read_text(encoding="utf-8"))
            host = socket.gethostname().split(".", 1)[0]
            for row in dev["devices"]:
                row["hostnames"] = [host] if row["id"] == "work-mbp" else [f"not-{host}"]
                if row["id"] == "work-mbp":
                    row.update(home="/nonexistent/fixture-home", brain="Projects/elsewhere")
            (self.ws / "02-shared-references").mkdir()
            (self.ws / "02-shared-references" / "devices.json").write_text(json.dumps(dev), encoding="utf-8")
            r = self.doctor("--check")
            self.assertIn("devices.json declares home /nonexistent/fixture-home", r.stdout, r.stdout + r.stderr)
            self.assertIn("devices.json declares brain Projects/elsewhere", r.stdout, r.stdout + r.stderr)
            next(d for d in dev["devices"] if d["id"] == "work-mbp").update(
                home=str(self.home), brain=os.path.relpath(self.ws, self.home))
            (self.ws / "02-shared-references" / "devices.json").write_text(json.dumps(dev), encoding="utf-8")
            r = self.doctor("--check")
            self.assertNotIn("devices.json declares", r.stdout, r.stdout + r.stderr)

        def test_pointer_takes_the_on_disk_spelling(self):
            """T10 rerun L-05: on a case-insensitive volume the pointer keeps the on-disk spelling."""
            real = os.path.realpath(self.ws)
            if not os.path.isdir(real.upper()) or real.upper() == real:
                self.skipTest("case-sensitive volume: another spelling is another path")
            (self.home / ".claude" / "workspace-brain-path").write_text(real.upper() + "\n")
            r = self.doctor("--quick")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual((self.home / ".claude" / "workspace-brain-path").read_text().strip(), real)

        def test_current_overlay_is_not_reported_outdated(self):
            frag = merge_settings.expand_env_home({"env": dist_overlay_env()}, self.home)
            (self.home / ".claude/settings.json").write_text(json.dumps({"env": frag["env"]}, indent=2) + "\n")
            r = self.doctor("--check")
            self.assertNotIn("outdated Claude identity overlay", r.stdout + r.stderr)
            self.assertNotIn("missing the Claude identity env overlay", r.stdout + r.stderr)
            self.assertNotIn("overlay env differs", r.stdout + r.stderr)
            self.assertIn("still rides the settings env", r.stdout)       # the old channel alone: a NOTE

        def _settings_with_hooks(self, env=None, env_file_hook=True):
            frag = json.loads((self.ws / "00-bootstrap/dist/settings-user-fragment.json").read_text())
            if not env_file_hook:
                for groups in frag["hooks"].values():
                    for g in groups:
                        g["hooks"] = [h for h in g["hooks"] if ENV_FILE_HOOK not in h["command"]]
            obj = dict(frag, **({"env": env} if env else {}))
            (self.home / ".claude/settings.json").write_text(json.dumps(obj, indent=2) + "\n")

        def test_env_file_channel_health_and_retire_pending(self):
            envf = self.home / ".config/snds-workspace" / OVERLAY_ENV_FILE
            shutil.copy2(self.ws / "00-bootstrap/dist/claude-overlay.env", envf)
            self._settings_with_hooks()
            r = self.doctor("--check")
            out = r.stdout + r.stderr
            for bad in ("claude-overlay.env differs", "no ws-hook env-file", "missing the Claude identity env overlay",
                        "outdated Claude identity overlay", "retire pending"):
                self.assertNotIn(bad, out)
            self._settings_with_hooks(env=merge_settings.expand_env_home({"env": dist_overlay_env()}, self.home)["env"])
            r = self.doctor()
            self.assertIn("retire pending", r.stdout)                     # both channels: a NOTE, not drift
            self.assertIn("--install-claude-overlay-retire-env", r.stdout)
            self._settings_with_hooks(env_file_hook=False)
            envf.write_text(envf.read_text() + "export WS_X='y'\n")
            r = self.doctor("--check")
            self.assertEqual(r.returncode, 1)
            self.assertIn(f"{OVERLAY_ENV_FILE} differs from dist", r.stdout)
            self.assertIn("no ws-hook env-file SessionStart entry", r.stdout)

        def test_nooverlay_sessions_are_counted_since_the_ack(self):
            state = self.home / ".claude/ws-state"
            state.mkdir(parents=True, exist_ok=True)
            (state / "ack-mark").write_text("2026-09-20T00:00:00\n")
            (state / "audit.log").write_text("2026-09-19T10:00:00 NOOVERLAY old-sess\n"
                                             "2026-09-21T10:00:00 OK   s1 cwd=/x\n"
                                             "2026-09-21T10:00:00 NOOVERLAY s1\n"
                                             "2026-09-22T10:00:00 NOOVERLAY s2\n")
            r = self.doctor("--check")
            self.assertEqual(r.returncode, 1)
            self.assertIn("ALERT: 2 Claude session(s) ran without the overlay", r.stdout)

        def test_quick_never_runs_installers(self):
            r = self.doctor("--quick", "--install-plugin")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assert_report_unchanged()
            self.assertFalse((self.home / ".config/snds-workspace/control").exists())
            self.assertIn("installers never run under --quick", r.stdout)

    # D147: runs the workspace app approves. A preview changes nothing; an approval stands in for
    # the terminal only, binds the run to the diff it previewed, and is spent on use.
    NO_TTY = {"human": False, "determined": True, "reasons": ["no-tty:stdin", "no-tty:stdout"]}
    NONE_TTY = {"stdin": False, "stdout": False}

    class TestAppApproval(Base):
        def setUp(self):
            super().setUp()
            self.plugin_target().parent.mkdir(parents=True)

        def approvals(self):
            return self.home / ".config" / "snds-workspace" / "control" / "approvals"

        def plan(self, name="plugin", **kw):
            kw.setdefault("verdict", AGENT)
            kw.setdefault("tty", NONE_TTY)
            rc, out, err = self.run_inst(name, plan=True, answer="n", **kw)
            return rc, (json.loads(out) if out.strip().startswith("{") else None), err

        def approve(self, label, plan_sha, *, by="person", created=None, mode=0o600, where=None):
            d = where or self.approvals()
            d.mkdir(parents=True, exist_ok=True)
            p = d / "a1.json"
            p.write_text(json.dumps({"schema_version": 1, "id": "a1", "label": label, "plan_sha": plan_sha,
                                     "by": by, "created": FIXED_NOW.timestamp() if created is None else created}))
            os.chmod(p, mode)
            return p

        def applied(self, p, **kw):
            kw.setdefault("verdict", NO_TTY)
            kw.setdefault("tty", NONE_TTY)
            return self.run_inst("plugin", approval_file=str(p), answer="n", **kw)

        def test_plan_writes_nothing_needs_no_person_and_names_its_fingerprint(self):
            rc, plan, err = self.plan()
            self.assertEqual(rc, 0, err)
            self.assertEqual((plan["label"], plan["action"], plan["changes"], plan["risk"]),
                             ("--install-plugin", "install", True, "backed-up"))
            self.assertTrue(set(APP_RISK) <= set(NAMES))
            self.assertIn(f"+++ {self.plugin_target()}", plan["text"])
            self.assertEqual(plan["plan_sha"], approval.plan_sha("--install-plugin", plan["text"]))
            self.assertEqual(self.spy.calls, [])
            self.assertFalse(self.plugin_target().exists())
            self.assertEqual(self.plan()[1]["plan_sha"], plan["plan_sha"], "the same state plans the same")

        def test_plan_refuses_an_installer_that_writes_before_asking(self):
            saved = HANDLERS["plugin"]
            HANDLERS["plugin"] = lambda ctx: pin_lib.fs("mkdir", ctx.home / "x") or 0
            try:
                rc, plan, err = self.plan()
            finally:
                HANDLERS["plugin"] = saved
            self.assertEqual((rc, plan), (4, None))
            self.assertIn("wrote before asking", err)
            self.assertFalse((self.home / "x").exists())

        def test_an_approval_applies_without_a_terminal_and_is_spent(self):
            _rc, plan, _e = self.plan()
            p = self.approve(plan["label"], plan["plan_sha"], by="standing")
            rc, out, err = self.applied(p)
            self.assertEqual(rc, 0, out + err)
            self.assertTrue(self.plugin_target().exists())
            self.assertFalse(p.exists(), "spent")
            self.assertEqual(self.log()[-1]["approval"], {"id": "a1", "by": "standing", "plan_sha": plan["plan_sha"]})
            self.assertEqual(self.applied(p)[0], 4, "a spent approval can't run again")

        def test_an_approval_never_covers_an_agent(self):
            _rc, plan, _e = self.plan()
            for verdict in (AGENT, UNDETERMINED,
                            {"human": False, "determined": True, "reasons": ["no-tty:stdin", "marker:CLAUDECODE"]}):
                p = self.approve(plan["label"], plan["plan_sha"])
                rc, _o, err = self.applied(p, verdict=verdict)
                self.assertEqual(rc, 4, err)
                self.assertIn("injected verdict", err)
            self.assertFalse(self.plugin_target().exists())

        def test_changes_since_the_preview_refuse_and_write_nothing(self):
            _rc, plan, _e = self.plan()
            p = self.approve(plan["label"], plan["plan_sha"])
            tgt = self.plugin_target()
            tgt.write_bytes(b'{"edited": true}\n')
            rc, _o, err = self.applied(p)
            self.assertEqual(rc, 4)
            self.assertIn("differ from the approved plan", err)
            self.assertEqual(tgt.read_bytes(), b'{"edited": true}\n')
            self.assertFalse(p.exists(), "spent even when refused")

        def test_bad_approvals_refuse_before_anything_is_written(self):
            _rc, plan, _e = self.plan()
            label, sha = plan["label"], plan["plan_sha"]
            cases = [
                (dict(label="--install-identity", plan_sha=sha), "approval is for"),
                (dict(label=label, plan_sha=sha, created=FIXED_NOW.timestamp() - 3600), "expired"),
                (dict(label=label, plan_sha=sha, mode=0o644), "private"),
                (dict(label=label, plan_sha=sha, where=self.td / "elsewhere"), "must be in"),
                (dict(label=label, plan_sha="0" * 63), "bad plan_sha"),
            ]
            for kw, needle in cases:
                lab, s = kw.pop("label"), kw.pop("plan_sha")
                p = self.approve(lab, s, **kw)
                rc, _o, err = self.applied(p)
                self.assertEqual(rc, 4, needle)
                self.assertIn(needle, err)
                self.assertTrue(p.exists(), f"a refused approval stays for inspection: {needle}")
                p.unlink()
            self.assertFalse(self.plugin_target().exists())

        def test_the_app_verdict_waives_only_the_terminal(self):
            self.assertEqual(pin_lib.app_verdict_reasons(NO_TTY, "x"), [])
            self.assertEqual(pin_lib.app_verdict_reasons(
                {"human": False, "determined": False, "reasons": [pin_lib.APP_WAIVED_UNDETERMINED]}, "x"), [])
            self.assertTrue(pin_lib.app_verdict_reasons(UNDETERMINED, "x"))
            self.assertTrue(pin_lib.app_verdict_reasons({"human": False, "determined": True, "reasons": []}, "x"))
            self.assertTrue(pin_lib.app_verdict_reasons(AGENT, "x"))
            self.assertEqual(self.run_inst("plugin", verdict=NO_TTY, tty=NONE_TTY)[0], 4, "no approval: the terminal rule holds")

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for cls in (TestInstaller, TestMcpInstall, TestUserSkillWrappers, TestHealFromPin, TestOverlayReplace,
                TestDoctorModes, TestAppApproval):
        if os.name == "nt":
            for name, why in WINDOWS_NOT_BUILT.items():
                if hasattr(cls, name):
                    setattr(cls, name, unittest.skip(f"Windows: {why}")(getattr(cls, name)))
        suite.addTests(loader.loadTestsFromTestCase(cls))
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    if os.name == "nt" and res.wasSuccessful() and res.skipped:  # stated, so the harness reads it as not verified
        print(f"SKIPPED (Windows): {len(res.skipped)} of {res.testsRun} cases could not run here; reasons above")
        return 3
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
