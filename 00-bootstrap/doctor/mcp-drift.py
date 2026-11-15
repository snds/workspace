#!/usr/bin/env python3
"""
mcp-drift.py — which MCP servers this device has, against what is declared. Report only.

For each tool on this machine that keeps an MCP server list in a file (the surfaces.json rows
that carry `mcp_config`), it reads the server NAMES and sorts them three ways:

    missing        declared for this device and tool, and not in the tool's config
    not declared   in the tool's config, and named by nothing in the workspace
    present        declared and found

    python3 00-bootstrap/doctor/mcp-drift.py              # human report
    python3 00-bootstrap/doctor/mcp-drift.py --check      # exit 1 when something is missing or unreadable
    python3 00-bootstrap/doctor/mcp-drift.py --json       # machine-readable
    python3 00-bootstrap/doctor/mcp-drift.py --notice     # one line, empty unless something is missing
    python3 00-bootstrap/doctor/mcp-drift.py --surface cursor
    python3 00-bootstrap/doctor/mcp-drift.py --self-test

It installs nothing, removes nothing and edits nothing. It makes no network call. It reads names
only: a command line, a web address, a header or a token is never kept and never printed.

WHAT THIS CANNOT DO.
A name in a config file proves a server is REGISTERED. It does not prove the server connects, is
signed in, or which account is behind it. That check needs the live tool list and stays with the
agent (capability-registry.md, `mcp-tool-present`). It also cannot see connectors added on
claude.ai (they belong to the account, not to a file), servers a plugin brings with it, or a
project's own MCP file. Never report a server as working on the strength of this script alone.

This file is in the pinned set (pin_lib.PINNED_PATHS), so `workspace-doctor.sh --check` may run
it. Run pinned, it reads surfaces.json and devices.json from the pinned tree and the capability
registry from the checkout named by --repo.

Declarations: `config_names`, `expect` and `mcp_ignore` in the json block of
02-shared-references/capability-registry.md. Where each tool keeps its list: `mcp_config` on the
rows of 02-shared-references/surfaces.json. Devices: 02-shared-references/devices.json.
Proposal and decisions T1-T6: 07-projects/19-workspace-brain/notes/mcp-drift-report-proposal_2026-11-12.md
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import platform
import re
import shutil
import socket
import sys
import tempfile
from pathlib import Path

REGISTRY_REL = "02-shared-references/capability-registry.md"
SURFACES_REL = "02-shared-references/surfaces.json"
DEVICES_REL = "02-shared-references/devices.json"
CASES_REL = "09-tools/fixtures/mcp_drift/cases.json"
SELF_REL = "00-bootstrap/doctor/mcp-drift.py"

OS_IDS = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}
# [mcp_servers.name] or [mcp_servers."a name"], with any deeper subtable after it.
TOML_HEADER = re.compile(r'^\s*\[\s*([A-Za-z0-9_-]+)\.(?:"([^"]+)"|([A-Za-z0-9_-]+))[^\]]*\]\s*(?:#.*)?$')
# The notice goes onto the session card and into the doctor's output, where an agent reads it.
# Only "tool: capability-id" pairs of this plain shape may appear there.
PLAIN = re.compile(r"^[a-z0-9-]{1,40}: [a-z0-9-]{1,40}$")
JSON_BLOCK = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def code_root() -> Path:
    """The tree this file sits in: the checkout, or the pinned lib when the doctor runs it."""
    return Path(__file__).resolve().parents[2]


def load_tables(code: Path, repo: Path | None = None) -> dict:
    """The three declared tables, reduced to what this check reads.

    surfaces.json and devices.json come from this file's own tree (both are pinned, so the pinned
    doctor reads its pinned copies). The capability registry is not pinned: it is read from `repo`,
    the workspace checkout, as data. Only ids of a plain shape from it can reach the one-line notice.
    """
    try:
        text = ((repo or code) / REGISTRY_REL).read_text(encoding="utf-8")
        m = JSON_BLOCK.search(text)
        if not m:
            raise ValueError("no json block")
        block = json.loads(m.group(1))
        surfaces = json.loads((code / SURFACES_REL).read_text(encoding="utf-8"))
        devices = json.loads((code / DEVICES_REL).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise SystemExit(f"FATAL: a declared table is unreadable — {e}")
    return {
        "tools": [r for r in surfaces.get("surfaces") or []
                  if isinstance(r, dict) and isinstance(r.get("mcp_config"), dict)],
        "devices": [d for d in devices.get("devices") or [] if isinstance(d, dict)],
        "capabilities": {k: c for k, c in (block.get("capabilities") or {}).items()
                         if isinstance(c, dict) and c.get("kind") == "mcp"},
        "ignore": [p for p in block.get("mcp_ignore") or [] if isinstance(p, str)],
    }


def resolve_device(devices: list, hostname: str) -> str | None:
    """Device id for a hostname, from devices.json. `.local` and letter case are ignored."""
    want = {hostname.lower(), hostname.lower().removesuffix(".local")}
    for d in devices:
        for h in d.get("hostnames") or []:
            if isinstance(h, str) and h.lower() in want:
                return d.get("id")
    return None


def config_path(cfg: dict, os_id: str, home: Path) -> Path | None:
    files = cfg.get("files") if isinstance(cfg.get("files"), dict) else {}
    raw = files.get(os_id) or files.get("any")
    if not isinstance(raw, str) or not raw.startswith("~/"):
        return None
    return home / raw[2:]


def _walk(node, keypath: list) -> list:
    """Every dict found at keypath under node; `*` matches any key."""
    nodes = [node]
    for key in keypath:
        nxt = []
        for n in nodes:
            if not isinstance(n, dict):
                continue
            if key == "*":
                nxt.extend(n.values())
            elif key in n:
                nxt.append(n[key])
        nodes = nxt
    return [n for n in nodes if isinstance(n, dict)]


def server_names(path: Path, cfg: dict) -> set | None:
    """Server names in one config file. Names only. None when the file cannot be read."""
    maps = [m for m in cfg.get("server_maps") or [] if isinstance(m, list) and m]
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    names: set = set()
    if cfg.get("format") == "toml":
        tables = {m[0] for m in maps}
        for line in text.splitlines():
            hit = TOML_HEADER.match(line)
            if hit and hit.group(1) in tables:
                names.add(hit.group(2) or hit.group(3))
        return names
    try:
        data = json.loads(text) if text.strip() else {}
    except ValueError:
        return None
    for keypath in maps:
        for found in _walk(data, keypath):
            names.update(k for k in found if isinstance(k, str))
    return names


def installed(row: dict, home: Path, which=shutil.which) -> bool:
    """Whether the tool looks installed here, from the row's install_probe. Unknown counts as yes."""
    probe = row.get("install_probe") if isinstance(row.get("install_probe"), dict) else {}
    items = [i for i in probe.get("any_of") or [] if isinstance(i, dict)]
    if not items:
        return True
    for item in items:
        if item.get("cmd") and which(item["cmd"]):
            return True
        p = item.get("path")
        if isinstance(p, str) and p:
            full = home / p[2:] if p.startswith("~/") else Path(p)
            if full.exists():
                return True
    return False


def _matches(name: str, patterns: list) -> bool:
    return any(fnmatch.fnmatchcase(name.lower(), p.lower()) for p in patterns)


def inspect(tables: dict, *, hostname: str, os_id: str, home: Path, only: list | None = None,
            which=shutil.which) -> dict:
    device = resolve_device(tables["devices"], hostname)
    caps = tables["capabilities"]
    out = {"hostname": hostname, "device": device, "os": os_id, "tools": {}, "missing": [],
           "not_declared": [], "unreadable": []}
    for row in tables["tools"]:
        tool = row.get("id")
        if only and tool not in only:
            continue
        cfg = row["mcp_config"]
        path = config_path(cfg, os_id, home)
        expected = sorted(cid for cid, c in caps.items()
                          if device and tool in ((c.get("expect") or {}).get(device) or []))
        state = {"expected": expected, "present": {}, "missing": [], "not_declared": [], "ignored": []}
        if path is None:
            state["status"] = "no config file on this system"
            names: set = set()
        elif not path.is_file():
            state["status"] = "no config file" if installed(row, home, which) else "not installed here"
            names = set()
        else:
            got = server_names(path, cfg)
            if got is None:
                state["status"] = "unreadable"
                out["unreadable"].append(tool)
                names = set()
            else:
                state["status"] = "read"
                names = got
        for name in sorted(names):
            owners = sorted(cid for cid, c in caps.items() if _matches(name, c.get("config_names") or []))
            if owners:
                state["present"][name] = owners
            elif _matches(name, tables["ignore"]):
                state["ignored"].append(name)
            else:
                state["not_declared"].append(name)
                out["not_declared"].append(f"{tool}: {name}")
        if state["status"] != "unreadable":
            held = {cid for owners in state["present"].values() for cid in owners}
            state["missing"] = [cid for cid in expected if cid not in held]
            out["missing"] += [f"{tool}: {cid}" for cid in state["missing"]]
        out["tools"][tool] = state
    return out


def notice_line(report: dict) -> str:
    """T5a: one line, only when a declared server is missing."""
    missing = [m for m in report["missing"] if PLAIN.match(m)]
    if not missing:
        return ""
    where = report["device"] or "this device"
    return (f"MCP servers missing on {where}: {', '.join(missing)}. "
            f"Run `python3 {SELF_REL}` for the full list.")


def format_report(report: dict) -> str:
    lines = ["MCP servers on this device — declared against found (names only)",
             f"  device : {report['device'] or '(not in devices.json) ' + report['hostname']}",
             f"  system : {report['os']}", ""]
    for tool, s in report["tools"].items():
        lines.append(f"  {tool} — {s['status']}")
        for cid in s["missing"]:
            lines.append(f"    ✗ missing       {cid}")
        for name in s["not_declared"]:
            lines.append(f"    ? not declared  {name}")
        for name, owners in s["present"].items():
            lines.append(f"    ✓ present       {name}  ({', '.join(owners)})")
        if s["ignored"]:
            lines.append(f"    · ignored       {', '.join(s['ignored'])}")
    lines.append("")
    if not report["device"]:
        lines.append("  This hostname is not in devices.json, so nothing can be expected here.")
    if not any(s["expected"] for s in report["tools"].values()):
        lines.append("  Nothing is declared for this device yet (`expect` in the capability registry),")
        lines.append("  so nothing can be reported missing.")
    lines.append("  A name here means REGISTERED. It does not mean the server connects or which")
    lines.append("  account is behind it. Connectors added on claude.ai, servers a plugin brings and")
    lines.append("  a project's own MCP file are not read.")
    return "\n".join(lines)


def self_test(root: Path) -> int:
    """Each case in the fixture file builds a fake home in a temp folder and checks the result."""
    try:
        spec = json.loads((root / CASES_REL).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"mcp-drift self-test: FAIL — {CASES_REL} unreadable: {e}")
        return 1
    tables, secret, failed = spec["tables"], spec["secret_marker"], 0
    for case in spec["cases"]:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            for rel, body in case.get("files", {}).items():
                target = home / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(body if isinstance(body, str) else json.dumps(body), encoding="utf-8")
            rep = inspect(tables, hostname=case["hostname"], os_id=case.get("os", "macos"), home=home,
                          only=case.get("only"), which=lambda _cmd: None)
            printed = "\n".join([format_report(rep), json.dumps(rep), notice_line(rep)])
            want = case["want"]
            got = {"missing": rep["missing"], "not_declared": rep["not_declared"],
                   "unreadable": rep["unreadable"], "notice": bool(notice_line(rep)),
                   "status": {t: s["status"] for t, s in rep["tools"].items()},
                   "present": {t: sorted(s["present"]) for t, s in rep["tools"].items() if s["present"]},
                   "ignored": {t: s["ignored"] for t, s in rep["tools"].items() if s["ignored"]}}
            problems = [f"{k}: want {v!r}, got {got.get(k)!r}" for k, v in want.items() if got.get(k) != v]
            if secret in printed:
                problems.append("a config VALUE reached the output")
            mark = "ok  " if not problems else "FAIL"
            print(f"  {mark} {case['name']}")
            for p in problems:
                print(f"         {p}")
            failed += bool(problems)
    total = len(spec["cases"])
    print(f"mcp-drift self-test: {'FAIL (' + str(failed) + ')' if failed else 'ok'} — {total} cases")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 when a declared server is missing or a config is unreadable")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--notice", action="store_true", help="one line for the session card; silent unless something is missing")
    ap.add_argument("--surface", action="append", metavar="TOOL", help="limit to one tool id (repeatable)")
    ap.add_argument("--as-host", metavar="HOSTNAME",
                    help="judge THIS machine's files against another device's expectations")
    ap.add_argument("--repo", metavar="DIR", type=Path,
                    help="the workspace checkout to read the capability registry from "
                         "(the doctor passes this when it runs the pinned copy)")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    root = code_root()
    if args.self_test:
        return self_test(root)
    tables = load_tables(root, args.repo)
    known = [r.get("id") for r in tables["tools"]]
    for s in args.surface or []:
        if s not in known:
            raise SystemExit(f"unknown tool `{s}` — the rows with mcp_config are: {', '.join(known)}")
    report = inspect(tables, hostname=args.as_host or socket.gethostname(),
                     os_id=OS_IDS.get(platform.system(), "linux"), home=Path.home(), only=args.surface)
    if args.as_json:
        print(json.dumps(report, indent=2))
    elif args.notice:
        line = notice_line(report)
        if line:
            print(line)
    else:
        print(format_report(report))
    if args.check:
        return 1 if (report["missing"] or report["unreadable"]) else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
