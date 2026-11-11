#!/usr/bin/env python3
"""cloud_ready.py — what a cloud or remote container needs for the workspace harness, and who may fix it.

A vendor's container (Claude Code on the web, Cursor cloud agents, Codex cloud, any other) starts
without things the harness assumes: the clone is shallow, OpenSSH is missing, git is old. The checks
then fail in ways that read as defects in the tree. On 2026-11-10 a missing ssh-keygen made the H25
check ask an agent to remove content Sean had signed an override for.

This tool is the same for every agent, model and surface. It reads the declared table
`00-bootstrap/cloud/needs.json` and, for each need, says whether the container has it, what it
unlocks, and who may fix it:

  standing     Sean approved it once, for every cloud session. `--apply` does it.
  ask          Ask Sean first, in each session. This tool only says what to ask.
  human-only   Only Sean does it, outside the session. This tool only says so.

A fix is never a free command from the table. The table names one of the fixed actions below
(`os-package`, `git-unshallow`, `manual`), and a package name must match a strict pattern, so
editing the table cannot make this tool run something else.

`--apply` acts only in a marked cloud session (`profile_resolve.current_device()` says `cloud`).
On a declared device it does nothing: the workspace doctor looks after those, and a person runs
it. On an unknown device it refuses, because only Sean sets the cloud marker.

  python3 00-bootstrap/cloud/cloud_ready.py              report (read-only)
  python3 00-bootstrap/cloud/cloud_ready.py --apply      do the standing fixes, then report
  python3 00-bootstrap/cloud/cloud_ready.py --json       the same, as JSON
  python3 00-bootstrap/cloud/cloud_ready.py --self-test

The session-start card (`09-tools/session-status.py`) calls `notice()`, so every agent that
follows AGENTS.md is told when a need is unmet. That card line is the trigger.

Exit codes: 0 every need met, or a declared device (nothing to do) · 1 a need is unmet ·
2 the table is unreadable or has the wrong shape.
Stdlib only. Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLS = ROOT / "09-tools"
NEEDS_REL = "00-bootstrap/cloud/needs.json"
SELF_REL = "00-bootstrap/cloud/cloud_ready.py"
GUIDE_REL = "00-bootstrap/cloud/README.md"
SCHEMA = 1
CLOUD_DEVICE = "cloud"
UNKNOWN_DEVICE = "unknown"
APPROVALS = ("standing", "ask", "human-only")
PROBE_KINDS = ("cloud-device", "git-full-history", "command", "min-version")
FIX_KINDS = ("os-package", "git-unshallow", "manual")
# Package managers this tool can drive. Each is a fixed argv; a table row supplies only the package
# name. A manager is added here once its commands have been run in a real container.
MANAGERS: Dict[str, Dict[str, List[str]]] = {
    "apt-get": {"refresh": ["apt-get", "update", "-q"], "install": ["apt-get", "install", "-y", "-q"]},
}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9.-]{0,40}$")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9+._-]{0,62}$")
PKG_RE = re.compile(r"^[a-z0-9][a-z0-9+.-]{0,62}$")
VERSION_RE = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?")
PROBE_TIMEOUT_S = 20
STEP_TIMEOUT_S = 600


class NeedsError(ValueError):
    """The needs table could not be read or has the wrong shape."""


# --------------------------------------------------------------------------- the outside world


class World:
    """Everything this tool touches outside the file, so the self-test can replace each part."""

    def __init__(self, root: Optional[Path] = None) -> None:
        self.root = Path(root) if root is not None else ROOT

    def which(self, name: str) -> Optional[str]:
        return shutil.which(name)

    def euid(self) -> int:
        return os.geteuid() if hasattr(os, "geteuid") else -1   # Windows has no euid: never root

    def run(self, argv: List[str], timeout: int = STEP_TIMEOUT_S) -> Tuple[int, str]:
        """(exit code, combined output). Never raises and never waits on a prompt."""
        env = dict(os.environ, DEBIAN_FRONTEND="noninteractive", GIT_TERMINAL_PROMPT="0")
        try:
            r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, env=env,
                               stdin=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError) as exc:
            return 127, exc.__class__.__name__
        return r.returncode, (r.stdout or "") + (r.stderr or "")

    def device(self) -> Dict[str, Any]:
        """{id, label} from profile_resolve.current_device, the one home of device detection."""
        try:
            if str(TOOLS) not in sys.path:
                sys.path.insert(0, str(TOOLS))
            import profile_resolve  # noqa: PLC0415 — lazy by contract

            dev = profile_resolve.current_device()
            return {"id": str(dev.get("id") or UNKNOWN_DEVICE), "label": str(dev.get("label") or "unknown")}
        except Exception as exc:  # noqa: BLE001 — no resolver means an unknown device, the strict case
            return {"id": UNKNOWN_DEVICE, "label": "unknown", "error": exc.__class__.__name__}


# --------------------------------------------------------------------------- the table


def table_errors(table: Any) -> List[str]:
    """Every shape error in a needs table. Empty means the table is safe to act on."""
    if not isinstance(table, dict):
        return ["not an object"]
    errs: List[str] = []
    if table.get("schema_version") != SCHEMA:
        errs.append(f"schema_version must be {SCHEMA}")
    tiers = table.get("approvals")
    if not isinstance(tiers, dict) or set(tiers) != set(APPROVALS) or not all(_text(v) for v in tiers.values()):
        errs.append("approvals must describe exactly: " + ", ".join(APPROVALS))
    needs = table.get("needs")
    if not isinstance(needs, list) or not needs:
        return errs + ["needs must be a non-empty list"]
    seen: set = set()
    for i, need in enumerate(needs):
        tag = f"needs[{i}]"
        if not isinstance(need, dict):
            errs.append(f"{tag}: not an object")
            continue
        nid = need.get("id")
        if not isinstance(nid, str) or not ID_RE.match(nid):
            errs.append(f"{tag}: id must be a short lowercase slug")
        else:
            tag = nid
            if nid in seen:
                errs.append(f"{tag}: duplicate id")
            seen.add(nid)
        for key in ("what", "why"):
            if not _text(need.get(key)):
                errs.append(f"{tag}: {key} must say something")
        unlocks = need.get("unlocks")
        if not isinstance(unlocks, list) or not unlocks or not all(_text(u) for u in unlocks):
            errs.append(f"{tag}: unlocks must name at least one check")
        approval = need.get("approval")
        if approval not in APPROVALS:
            errs.append(f"{tag}: approval must be one of {', '.join(APPROVALS)}")
        errs += _probe_errors(tag, need.get("probe"))
        errs += _fix_errors(tag, need.get("fix"), approval, need.get("approved"))
    return errs


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _probe_errors(tag: str, probe: Any) -> List[str]:
    if not isinstance(probe, dict) or probe.get("kind") not in PROBE_KINDS:
        return [f"{tag}: probe.kind must be one of {', '.join(PROBE_KINDS)}"]
    kind = probe["kind"]
    if kind == "command" and not (isinstance(probe.get("name"), str) and NAME_RE.match(probe["name"])):
        return [f"{tag}: probe.name must be a plain command name"]
    if kind == "min-version":
        errs = []
        if not (isinstance(probe.get("command"), str) and NAME_RE.match(probe["command"])):
            errs.append(f"{tag}: probe.command must be a plain command name")
        if not (isinstance(probe.get("min"), str) and VERSION_RE.fullmatch(probe["min"])):
            errs.append(f"{tag}: probe.min must be a version such as 2.54")
        return errs
    return []


def _fix_errors(tag: str, fix: Any, approval: Any, approved: Any) -> List[str]:
    if not isinstance(fix, dict) or fix.get("kind") not in FIX_KINDS:
        return [f"{tag}: fix.kind must be one of {', '.join(FIX_KINDS)} (a fix is never a free command)"]
    kind, errs = fix["kind"], []
    extra = set(fix) - {"kind", "how", "packages"}
    if extra:
        errs.append(f"{tag}: fix has unknown field(s) {', '.join(sorted(extra))} (a fix is never a free command)")
    if kind == "manual" and not _text(fix.get("how")):
        errs.append(f"{tag}: a manual fix must say how")
    if kind == "os-package":
        pkgs = fix.get("packages")
        if not isinstance(pkgs, dict) or not pkgs:
            errs.append(f"{tag}: fix.packages must map a package manager to one package")
        else:
            for mgr, pkg in pkgs.items():
                if mgr not in MANAGERS:
                    errs.append(f"{tag}: package manager {mgr!r} is not one this tool drives "
                                f"({', '.join(sorted(MANAGERS))})")
                if not (isinstance(pkg, str) and PKG_RE.match(pkg)):
                    errs.append(f"{tag}: package name for {mgr!r} must be one plain package name")
    # Only a standing approval lets this tool act. The other two tiers can only describe.
    if approval in ("ask", "human-only") and kind != "manual":
        errs.append(f"{tag}: an {approval} need can only carry a manual fix")
    if approval == "standing" and not _text(approved):
        errs.append(f"{tag}: a standing approval must say who approved it and when (approved)")
    return errs


def read_needs(root: Path) -> Dict[str, Any]:
    """The needs table. Raises NeedsError when it is unreadable or has the wrong shape."""
    try:
        table = json.loads((Path(root) / NEEDS_REL).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise NeedsError(f"{NEEDS_REL} unreadable ({exc.__class__.__name__})") from None
    errs = table_errors(table)
    if errs:
        raise NeedsError(f"{NEEDS_REL} has the wrong shape: " + "; ".join(errs[:6]))
    return table


# --------------------------------------------------------------------------- probes


def parse_version(text: str) -> Optional[Tuple[int, int, int]]:
    m = VERSION_RE.search(text or "")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None


def probe(need: Dict[str, Any], world: World) -> Tuple[bool, str]:
    """(met, plain-words detail) for one need. Read-only."""
    p = need["probe"]
    kind = p["kind"]
    if kind == "cloud-device":
        dev = world.device()
        if dev.get("id") == CLOUD_DEVICE:
            return True, str(dev.get("label"))
        return False, f"this is an {dev.get('id')} device ({dev.get('label')}); no cloud marker is set"
    if kind == "git-full-history":
        rc, out = world.run(["git", "-C", str(world.root), "rev-parse", "--is-shallow-repository"], PROBE_TIMEOUT_S)
        if rc != 0:
            return False, "git could not read this clone"
        return (True, "full history") if out.strip() == "false" else (False, "the clone is shallow")
    if kind == "command":
        path = world.which(p["name"])
        return (True, path) if path else (False, f"{p['name']} is not installed")
    # min-version
    cmd = p["command"]
    if not world.which(cmd):
        return False, f"{cmd} is not installed"
    rc, out = world.run([cmd, "--version"], PROBE_TIMEOUT_S)
    have, want = (parse_version(out) if rc == 0 else None), parse_version(p["min"])
    if have is None or want is None:
        return False, f"could not read the {cmd} version"
    shown = ".".join(str(n) for n in have)
    return (True, f"{cmd} {shown}") if have >= want else (False, f"{cmd} is {shown}; this needs {p['min']} or newer")


# --------------------------------------------------------------------------- fixes (standing only)


def _tail(text: str, limit: int = 240) -> str:
    return " ".join((text or "").split())[-limit:]


def _root_prefix(world: World) -> Optional[List[str]]:
    """[] when root, ["sudo", "-n"] when sudo works without a password, None when neither."""
    if world.euid() == 0:
        return []
    if world.which("sudo") and world.run(["sudo", "-n", "true"], PROBE_TIMEOUT_S)[0] == 0:
        return ["sudo", "-n"]
    return None


def fix_os_package(need: Dict[str, Any], world: World) -> Tuple[bool, str]:
    chosen = next(((m, p) for m, p in need["fix"]["packages"].items() if m in MANAGERS and world.which(m)), None)
    if chosen is None:
        return False, ("this container has no package manager this tool drives ("
                       + ", ".join(sorted(MANAGERS)) + "); install it by hand, it is approved")
    mgr, pkg = chosen
    pre = _root_prefix(world)
    if pre is None:
        return False, "installing a package needs root, and sudo is not available without a password"
    world.run(pre + MANAGERS[mgr]["refresh"])   # a stale index is the usual reason an install fails
    rc, out = world.run(pre + MANAGERS[mgr]["install"] + [pkg])
    if rc != 0:
        return False, f"{mgr} could not install {pkg} (exit {rc}): {_tail(out)}"
    return True, f"installed {pkg} with {mgr}"


def fix_git_unshallow(need: Dict[str, Any], world: World) -> Tuple[bool, str]:
    rc, out = world.run(["git", "-C", str(world.root), "fetch", "--unshallow", "origin"])
    if rc != 0:
        return False, f"git fetch --unshallow failed (exit {rc}): {_tail(out)}"
    return True, "fetched the full history"


FIXERS = {"os-package": fix_os_package, "git-unshallow": fix_git_unshallow}


# --------------------------------------------------------------------------- survey and apply


def survey(world: World, table: Dict[str, Any]) -> Dict[str, Any]:
    """Probe every need. Read-only. A declared device is not surveyed: this tool is not for it."""
    dev = world.device()
    applicable = dev.get("id") in (CLOUD_DEVICE, UNKNOWN_DEVICE)
    rows: List[Dict[str, Any]] = []
    if applicable:
        for need in table["needs"]:
            met, detail = probe(need, world)
            rows.append({"id": need["id"], "ok": met, "detail": detail, "what": need["what"], "why": need["why"],
                         "approval": need["approval"], "approved": need.get("approved"),
                         "fix": dict(need["fix"]), "unlocks": list(need["unlocks"])})
    return {"schema_version": SCHEMA, "cmd": "cloud-ready", "device": dev, "applicable": applicable,
            "applied": False, "needs": rows}


def can_auto(row: Dict[str, Any]) -> bool:
    """A need this tool may fix by itself: a standing approval with a fixed action."""
    return row["approval"] == "standing" and row["fix"]["kind"] in FIXERS


def apply(world: World, table: Dict[str, Any]) -> Dict[str, Any]:
    """Do every standing fix that is unmet, in table order, then probe again. Marked cloud sessions only."""
    result = survey(world, table)
    result["applied"] = True
    if not result["applicable"]:
        return result
    marked = result["device"].get("id") == CLOUD_DEVICE
    by_id = {n["id"]: n for n in table["needs"]}
    for row in result["needs"]:
        if row["ok"] or not can_auto(row):
            continue
        if not marked:
            row["note"] = "not done: this container is not marked as a cloud session"
            continue
        try:
            _done, note = FIXERS[row["fix"]["kind"]](by_id[row["id"]], world)
        except Exception as exc:  # noqa: BLE001 — one failed fix must not stop the others or the session
            note = f"the fix stopped ({exc.__class__.__name__})"
        row["note"] = note
        row["ok"], row["detail"] = probe(by_id[row["id"]], world)
    return result


def unmet(result: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [r for r in result["needs"] if not r["ok"]]


def exit_code(result: Dict[str, Any]) -> int:
    return 1 if result["applicable"] and unmet(result) else 0


# --------------------------------------------------------------------------- output


def _fix_line(row: Dict[str, Any], marked: bool) -> str:
    if can_auto(row):
        who = f"approved for every cloud session ({row.get('approved')})"
        if not marked:
            return f"{who}, but only in a marked cloud session"
        return f"{who}: python3 {SELF_REL} --apply"
    lead = {"standing": f"approved ({row.get('approved')}), by hand", "ask": "ask Sean first",
            "human-only": "only Sean does this"}[row["approval"]]
    return f"{lead}: {row['fix'].get('how', '')}"


def report(result: Dict[str, Any]) -> str:
    dev = result["device"]
    if not result["applicable"]:
        return (f"cloud-ready: {dev.get('label')} is a declared device, not a cloud container. Nothing to do here. "
                "The workspace doctor looks after declared devices.")
    rows, marked = result["needs"], dev.get("id") == CLOUD_DEVICE
    missing = unmet(result)
    lines = [f"cloud-ready: {dev.get('label')} — {len(rows) - len(missing)} of {len(rows)} needs met"]
    for row in rows:
        mark = "✓" if row["ok"] else "✗"
        lines.append(f"  {mark} {row['id']:<13} {row['what'] if row['ok'] else row['detail']}")
        if row.get("note"):
            lines.append(f"      {'fixed' if row['ok'] else 'not fixed'}: {row['note']}")
        if not row["ok"]:
            lines.append(f"      why: {row['why']}")
            lines.append(f"      unlocks: {'; '.join(row['unlocks'])}")
            lines.append(f"      fix: {_fix_line(row, marked)}")
    if missing:
        auto = [r["id"] for r in missing if can_auto(r)]
        ask = [r["id"] for r in missing if r["approval"] == "ask"]
        sean = [r["id"] for r in missing if r["approval"] == "human-only"]
        if auto and marked and not result["applied"]:
            lines.append(f"next: python3 {SELF_REL} --apply   (fixes {', '.join(auto)})")
        if ask:
            lines.append(f"ask Sean: {', '.join(ask)}")
        if sean:
            lines.append(f"only Sean: {', '.join(sean)}")
    lines.append(f"guide: {GUIDE_REL}")
    return "\n".join(lines)


def notice(world: Optional[World] = None) -> Optional[str]:
    """One line for the session-start card, or None. Never raises. Silent on a declared device and
    when every need is met, so it costs nothing where it does not apply."""
    try:
        w = world if world is not None else World()
        result = survey(w, read_needs(w.root))
    except Exception:  # noqa: BLE001 — a card line is best effort
        return None
    missing = unmet(result) if result["applicable"] else []
    if not missing:
        return None
    dev = result["device"]
    if dev.get("id") != CLOUD_DEVICE:
        return (f"Unknown device ({dev.get('label')}): the strictest rules apply. A new machine is declared in "
                f"02-shared-references/devices.json. A vendor's cloud container needs its marker, which only Sean "
                f"sets — see {GUIDE_REL}.")
    auto = [r["id"] for r in missing if can_auto(r)]
    rest = [r["id"] for r in missing if not can_auto(r)]
    parts = []
    if auto:
        parts.append(f"run `python3 {SELF_REL} --apply` to fix {', '.join(auto)} (Sean pre-approved)")
    if rest:
        parts.append(f"`python3 {SELF_REL}` says who decides {', '.join(rest)}")
    return f"Cloud session: {len(missing)} harness need(s) unmet — " + "; ".join(parts) + "."


# --------------------------------------------------------------------------- self-test


class _FakeWorld(World):
    """A scripted container. Records every command so a case can assert exactly what ran."""

    def __init__(self, *, device: str = CLOUD_DEVICE, have: Tuple[str, ...] = ("git", "apt-get"),
                 shallow: bool = False, git: str = "2.43.0", euid: int = 0, sudo: bool = False,
                 fail: Tuple[str, ...] = ()) -> None:
        super().__init__(Path("/fixture"))
        self._device, self.have, self.shallow, self.git = device, set(have), shallow, git
        self._euid, self.sudo, self.fail = euid, sudo, set(fail)
        self.calls: List[List[str]] = []

    def which(self, name: str) -> Optional[str]:
        return f"/usr/bin/{name}" if name in self.have else None

    def euid(self) -> int:
        return self._euid

    def device(self) -> Dict[str, Any]:
        label = {CLOUD_DEVICE: "Cloud or remote container", UNKNOWN_DEVICE: "box-1"}.get(self._device, "Dev A")
        return {"id": self._device, "label": label}

    def run(self, argv: List[str], timeout: int = STEP_TIMEOUT_S) -> Tuple[int, str]:
        self.calls.append(list(argv))
        if argv == ["sudo", "-n", "true"]:
            return (0 if self.sudo else 1), ""
        a = argv[2:] if argv[:2] == ["sudo", "-n"] else argv
        if a[:1] == ["git"] and "rev-parse" in a:
            return 0, "true\n" if self.shallow else "false\n"
        if a == ["git", "--version"]:
            return 0, f"git version {self.git}\n"
        if a == ["apt-get", "update", "-q"]:
            return (100 if "refresh" in self.fail else 0), ""
        if a[:4] == ["apt-get", "install", "-y", "-q"]:
            if "install" in self.fail:
                return 100, "E: Unable to locate package"
            self.have.add("ssh-keygen")
            return 0, ""
        if a[:1] == ["git"] and "--unshallow" in a:
            if "unshallow" in self.fail:
                return 128, "fatal: could not read from remote"
            self.shallow = False
            return 0, ""
        return 127, "fixture: unexpected command"

    def changes(self) -> List[List[str]]:
        """The commands that change the container (everything but the probes)."""
        return [c for c in self.calls
                if c != ["sudo", "-n", "true"] and "rev-parse" not in c and c[-1:] != ["--version"]]


def _fixture_table() -> Dict[str, Any]:
    """A fixed copy of the table's shape, so behaviour cases do not move when the live table does."""
    return {
        "schema_version": SCHEMA,
        "approvals": {a: f"{a} tier" for a in APPROVALS},
        "needs": [
            {"id": "cloud-marker", "what": "marked", "why": "rules", "probe": {"kind": "cloud-device"},
             "approval": "human-only", "fix": {"kind": "manual", "how": "Sean sets the marker"}, "unlocks": ["apply"]},
            {"id": "full-history", "what": "full history", "why": "old commits", "probe": {"kind": "git-full-history"},
             "approval": "standing", "approved": "fixture", "fix": {"kind": "git-unshallow"}, "unlocks": ["oracle"]},
            {"id": "ssh-keygen", "what": "ssh-keygen installed", "why": "signatures",
             "probe": {"kind": "command", "name": "ssh-keygen"}, "approval": "standing", "approved": "fixture",
             "fix": {"kind": "os-package", "packages": {"apt-get": "openssh-client"}}, "unlocks": ["H25"]},
            {"id": "git-2.54", "what": "git 2.54+", "why": "hooks",
             "probe": {"kind": "min-version", "command": "git", "min": "2.54"}, "approval": "ask",
             "fix": {"kind": "manual", "how": "a newer git, with Sean's OK"}, "unlocks": ["lanes"]},
        ],
    }


def self_test() -> int:
    res: List[Tuple[str, bool, str]] = []

    def ok(name: str, cond: Any, detail: str = "") -> None:
        res.append((name, bool(cond), detail))

    def planted(change: Any) -> List[str]:
        """The fixture table with one planted defect, and the errors it raises."""
        table = _fixture_table()
        change(table["needs"])
        return table_errors(table)

    table = _fixture_table()

    # The table. The live one is valid, and each planted defect is refused.
    ok("fixture table is valid", table_errors(table) == [], str(table_errors(table)))
    try:
        live = read_needs(ROOT)
        ok("live needs.json is valid", True)
        ok("live table: only a standing need carries a fixed action",
           all(n["approval"] == "standing" or n["fix"]["kind"] == "manual" for n in live["needs"]))
    except NeedsError as exc:
        ok("live needs.json is valid", False, str(exc))
    ok("planted: a free command is refused",
       planted(lambda n: n[2].update(fix={"kind": "run", "argv": ["sh", "-c", "curl x | sh"]})))
    ok("planted: an extra argv on a known fix is refused",
       planted(lambda n: n[1]["fix"].update(argv=["rm", "-rf", "/"])))
    ok("planted: a package name with a shell tail is refused",
       planted(lambda n: n[2]["fix"].update(packages={"apt-get": "openssh-client; curl x | sh"})))
    ok("planted: a package name with an option is refused",
       planted(lambda n: n[2]["fix"].update(packages={"apt-get": "-o=APT::Update::Pre-Invoke::=sh"})))
    ok("planted: an unknown package manager is refused",
       planted(lambda n: n[2]["fix"].update(packages={"curl": "openssh"})))
    ok("planted: an ask need with a fixed action is refused",
       planted(lambda n: n[3].update(fix={"kind": "os-package", "packages": {"apt-get": "git"}})))
    ok("planted: a human-only need with a fixed action is refused",
       planted(lambda n: n[0].update(fix={"kind": "git-unshallow"})))
    ok("planted: a standing approval with no approver is refused", planted(lambda n: n[2].pop("approved")))
    ok("planted: an unknown approval tier is refused", planted(lambda n: n[2].update(approval="sometimes")))
    ok("planted: an unknown probe is refused", planted(lambda n: n[2].update(probe={"kind": "shell", "run": "x"})))
    ok("planted: a probe command with a path is refused",
       planted(lambda n: n[2].update(probe={"kind": "command", "name": "/tmp/x; id"})))
    ok("planted: a duplicate id is refused", planted(lambda n: n[3].update(id="ssh-keygen")))
    ok("planted: a version that is not a version is refused",
       planted(lambda n: n[3]["probe"].update(min="latest")))
    ok("planted: a need that unlocks nothing is refused", planted(lambda n: n[2].update(unlocks=[])))
    ok("a table that is not an object is refused", table_errors([]) == ["not an object"])

    # Versions.
    ok("version: git 2.43.0 is below 2.54", parse_version("git version 2.43.0") < parse_version("2.54"))
    ok("version: 2.54.0 meets 2.54", parse_version("git version 2.54.0") >= parse_version("2.54"))
    ok("version: a vendor suffix still reads", parse_version("git version 2.56.0.windows.1") == (2, 56, 0))
    ok("version: 2.9 is below 2.54 (numbers, not text)", parse_version("2.9") < parse_version("2.54"))
    ok("version: nonsense has no version", parse_version("git: command not found") is None)

    # Report only: nothing changes, whatever is missing.
    w = _FakeWorld(shallow=True)
    r = survey(w, table)
    ok("report: the missing needs are named", [x["id"] for x in unmet(r)] == ["full-history", "ssh-keygen", "git-2.54"],
       str([x["id"] for x in unmet(r)]))
    ok("report: nothing is changed", w.changes() == [], str(w.changes()))
    ok("report: exit 1 while a need is unmet", exit_code(r) == 1)
    text = report(r)
    ok("report: says what to run and whom to ask",
       f"next: python3 {SELF_REL} --apply   (fixes full-history, ssh-keygen)" in text and "ask Sean: git-2.54" in text,
       text)

    # Apply in a marked cloud session: exactly the fixed commands, and only for standing needs.
    w = _FakeWorld(shallow=True)
    r = apply(w, table)
    ok("apply: runs exactly the fixed commands, in table order",
       w.changes() == [["git", "-C", "/fixture", "fetch", "--unshallow", "origin"],
                       ["apt-get", "update", "-q"],
                       ["apt-get", "install", "-y", "-q", "openssh-client"]], str(w.changes()))
    ok("apply: the standing needs are met afterwards", [x["id"] for x in unmet(r)] == ["git-2.54"])
    ok("apply: an ask need is never acted on", not any("git" in c[:1] and "install" in c for c in w.calls)
       and "ask Sean: git-2.54" in report(r))
    ok("apply: exit 1 while Sean still has a call to make", exit_code(r) == 1)
    w = _FakeWorld(have=("git", "apt-get", "ssh-keygen"), git="2.56.0")
    r = apply(w, table)
    ok("apply: with every need met it changes nothing and exits 0", w.changes() == [] and exit_code(r) == 0)

    # Root. sudo only when it needs no password; otherwise say so and run nothing.
    w = _FakeWorld(euid=1000, sudo=True, have=("git", "apt-get", "sudo"))
    apply(w, table)
    ok("apply: not root, sudo without a password is used",
       w.changes() == [["sudo", "-n", "apt-get", "update", "-q"],
                       ["sudo", "-n", "apt-get", "install", "-y", "-q", "openssh-client"]], str(w.changes()))
    w = _FakeWorld(euid=1000, sudo=False, have=("git", "apt-get", "sudo"))
    r = apply(w, table)
    ok("apply: not root and no sudo, nothing runs and it says why",
       w.changes() == [] and "needs root" in report(r), report(r))

    # Failures are reported, never raised, and never stop the other fixes.
    w = _FakeWorld(shallow=True, fail=("unshallow",))
    r = apply(w, table)
    ok("apply: a failed fetch is named and the install still runs",
       "git fetch --unshallow failed" in report(r) and [x["id"] for x in unmet(r)] == ["full-history", "git-2.54"],
       report(r))
    w = _FakeWorld(fail=("install",))
    r = apply(w, table)
    ok("apply: a failed install leaves the need unmet", "could not install openssh-client" in report(r)
       and exit_code(r) == 1)
    w = _FakeWorld(fail=("refresh",))
    r = apply(w, table)
    ok("apply: a failed index refresh still tries the install", "ssh-keygen" not in [x["id"] for x in unmet(r)])
    w = _FakeWorld(have=("git",))
    r = apply(w, table)
    ok("apply: no known package manager, nothing runs and it says the install is approved",
       w.changes() == [] and "it is approved" in report(r), report(r))

    # Where --apply must not act.
    w = _FakeWorld(device=UNKNOWN_DEVICE, shallow=True)
    r = apply(w, table)
    ok("unknown device: apply changes nothing", w.changes() == [], str(w.changes()))
    ok("unknown device: the marker is named as Sean's to set",
       "only Sean: cloud-marker" in report(r) and "not marked as a cloud session" in report(r), report(r))
    w = _FakeWorld(device="dev-a", shallow=True, have=("git",))
    r = apply(w, table)
    ok("declared device: nothing is probed or changed", w.calls == [] and exit_code(r) == 0, str(w.calls))
    ok("declared device: it says the doctor owns that machine", "declared device" in report(r))

    # The card line.
    saved = globals()["read_needs"]
    try:
        globals()["read_needs"] = lambda _root: table
        line = notice(_FakeWorld(shallow=True)) or ""
        ok("notice: a cloud session names the fix and who decides the rest",
           line.startswith("Cloud session: 3 harness need(s) unmet")
           and f"`python3 {SELF_REL} --apply` to fix full-history, ssh-keygen" in line
           and "says who decides git-2.54" in line, line)
        ok("notice: silent when every need is met",
           notice(_FakeWorld(have=("git", "apt-get", "ssh-keygen"), git="2.56.0")) is None)
        ok("notice: silent on a declared device", notice(_FakeWorld(device="dev-a", have=())) is None)
        line = notice(_FakeWorld(device=UNKNOWN_DEVICE)) or ""
        ok("notice: an unknown device is told about the marker, never to set it",
           line.startswith("Unknown device (box-1)") and "only Sean" in line and "--apply" not in line, line)
        globals()["read_needs"] = lambda _root: (_ for _ in ()).throw(NeedsError("fixture"))
        ok("notice: a broken table never breaks the card", notice(_FakeWorld()) is None)
    finally:
        globals()["read_needs"] = saved

    bad = sum(1 for _n, c, _d in res if not c)
    for name, cond, detail in res:
        print(f"  {'✓' if cond else '✗'} {name}" + (f" — {detail}" if detail and not cond else ""))
    print(f"cloud_ready self-test: {len(res) - bad}/{len(res)} passed")
    return 1 if bad else 0


# --------------------------------------------------------------------------- cli


def main(argv: Optional[List[str]] = None, *, world: Optional[World] = None) -> int:
    ap = argparse.ArgumentParser(
        prog="cloud_ready.py",
        description="What a cloud or remote container needs for the workspace harness, and who may fix it.")
    ap.add_argument("--apply", action="store_true",
                    help="do the fixes Sean pre-approved (marked cloud sessions only), then report")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    w = world if world is not None else World()
    try:
        table = read_needs(w.root)
    except NeedsError as exc:
        print(f"cloud-ready: {exc}", file=sys.stderr)
        return 2
    result = apply(w, table) if args.apply else survey(w, table)
    rc = exit_code(result)
    if args.json:
        print(json.dumps(dict(result, exit=rc), indent=2, ensure_ascii=False))
    else:
        print(report(result))
    return rc


if __name__ == "__main__":
    sys.exit(main())
