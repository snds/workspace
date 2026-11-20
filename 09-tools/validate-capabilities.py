#!/usr/bin/env python3
"""
validate-capabilities.py — enforce the capability-dependency contract.

The canonical capability data lives in a fenced ```json block inside
`02-shared-references/capability-registry.md`. Skills declare `requires: [<id>]`
in frontmatter (carried into `03-skills/skills.registry.json` by build-registry.py).

This gate checks, with no third-party deps:
  - each capability entry is well-formed (kind/detect/install/fallback/powers);
  - `fallback` is degrade|block|route; a `route` names a real `fallback_skill`;
  - `status`, when present, is adopted|pilot (a pilot's claims, evidence and deadline are
    checked by `capability-trial.py validate`);
  - every `powers` target is a real skill;
  - every skill `requires:` id resolves to a capability;
  - reciprocity: skill requires C  <=>  C.powers lists skill;
  - every capability id is documented in prose (outside the JSON block).
  - MCP drift fields (read by 00-bootstrap/doctor/mcp-drift.py), optional on an `mcp` capability:
    `config_names` (name patterns) and `expect` ({device id or `*`: [tool ids]}); device ids resolve in
    devices.json and tool ids in the surfaces.json rows that carry `mcp_config`.

Usage:
  python3 09-tools/validate-capabilities.py            # report
  python3 09-tools/validate-capabilities.py --check     # same; nonzero exit on any error
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG_MD = ROOT / "02-shared-references" / "capability-registry.md"
SKILLS_REG = ROOT / "03-skills" / "skills.registry.json"

VALID_KINDS = {"mcp", "cli", "env"}
VALID_FALLBACKS = {"degrade", "block", "route"}
VALID_STATUS = {"adopted", "pilot"}  # optional; absent means adopted. A pilot is on trial: capability-trial.py
REQUIRED_FIELDS = {"kind", "provides", "detect", "install", "fallback", "powers"}

JSON_BLOCK = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)
REFS = ROOT / "02-shared-references"


def load_drift_tables(refs=REFS):
    """(device ids, tool ids that carry mcp_config) from devices.json and surfaces.json."""
    devices = json.loads((refs / "devices.json").read_text(encoding="utf-8"))
    surfaces = json.loads((refs / "surfaces.json").read_text(encoding="utf-8"))
    dev_ids = {d.get("id") for d in devices.get("devices") or [] if isinstance(d, dict)}
    tool_ids = {s.get("id") for s in surfaces.get("surfaces") or []
                if isinstance(s, dict) and isinstance(s.get("mcp_config"), dict)}
    return dev_ids, tool_ids


def _name_list(v):
    return isinstance(v, list) and all(isinstance(x, str) and x.strip() for x in v)


def check_drift_fields(caps, dev_ids, tool_ids, ignore=None):
    """Errors for the MCP drift fields. Separate from check_contract: these need two more tables."""
    errors = []
    if ignore is not None and not _name_list(ignore):
        errors.append("mcp_ignore must be a list of name patterns")
    for cid, c in caps.items():
        if not isinstance(c, dict) or c.get("kind") != "mcp":
            continue
        # Both fields are optional: an entry without them can never be matched or called missing
        # (a server registered under its name shows as "not declared"). Shape is checked when present.
        if "config_names" in c and (not _name_list(c["config_names"]) or not c["config_names"]):
            errors.append(f"capability '{cid}': config_names must be a non-empty list of name patterns")
        if "expect" not in c:
            continue
        if "config_names" not in c:
            errors.append(f"capability '{cid}': expect needs config_names, or nothing can ever satisfy it")
        expect = c["expect"]
        if not isinstance(expect, dict):
            errors.append(f"capability '{cid}': expect must be an object of device id -> tool ids")
            continue
        for dev, tools in expect.items():
            if dev != "*" and dev not in dev_ids:   # `*` = every declared device
                errors.append(f"capability '{cid}': expect names device '{dev}', which is not in devices.json")
            if not _name_list(tools) or not tools:
                errors.append(f"capability '{cid}': expect['{dev}'] must be a non-empty list of tool ids")
                continue
            for tool in tools:
                if tool not in tool_ids:
                    errors.append(f"capability '{cid}': expect['{dev}'] names tool '{tool}', "
                                  "which has no mcp_config row in surfaces.json")
    return errors


def load_capabilities():
    text = REG_MD.read_text(encoding="utf-8")
    m = JSON_BLOCK.search(text)
    if not m:
        raise SystemExit(f"✗ no ```json block found in {REG_MD}")
    data = json.loads(m.group(1))
    prose = text[: m.start()] + text[m.end():]
    return data.get("capabilities", {}), prose


def check_contract(caps, skills, prose):
    """Return (errors, warnings) for the capability/skill contract."""
    errors, warnings = [], []
    for cid, c in caps.items():
        missing = REQUIRED_FIELDS - set(c)
        if missing:
            errors.append(f"capability '{cid}' missing field(s): {', '.join(sorted(missing))}")
            continue
        if c["kind"] not in VALID_KINDS:
            errors.append(f"capability '{cid}': kind '{c['kind']}' not in {sorted(VALID_KINDS)}")
        if c["fallback"] not in VALID_FALLBACKS:
            errors.append(f"capability '{cid}': fallback '{c['fallback']}' not in {sorted(VALID_FALLBACKS)}")
        if "status" in c and c["status"] not in VALID_STATUS:
            errors.append(f"capability '{cid}': status '{c['status']}' not in {sorted(VALID_STATUS)}")
        if c["fallback"] == "route":
            fs = c.get("fallback_skill")
            if not fs:
                errors.append(f"capability '{cid}': fallback=route but no fallback_skill")
            elif fs not in skills:
                errors.append(f"capability '{cid}': fallback_skill '{fs}' is not a known skill")
        for p in c.get("powers", []):
            if p not in skills:
                errors.append(f"capability '{cid}': powers '{p}' is not a known skill")
        if cid not in prose:
            warnings.append(f"capability '{cid}' is not documented in prose (only in the JSON block)")

    for name, s in skills.items():
        for rid in s.get("requires", []) or []:
            if rid not in caps:
                errors.append(f"skill '{name}' requires '{rid}', which is not in the capability registry")
            elif name not in caps[rid].get("powers", []):
                errors.append(
                    f"reciprocity: skill '{name}' requires '{rid}' but '{rid}'.powers does not list '{name}'"
                )

    for cid, c in caps.items():
        for p in c.get("powers", []):
            if p in skills and cid not in (skills[p].get("requires", []) or []):
                errors.append(
                    f"reciprocity: '{cid}'.powers lists '{p}' but skill '{p}' does not require '{cid}'"
                )
    return errors, warnings


def main():
    errors, warnings = [], []
    caps, prose = load_capabilities()
    reg = json.loads(SKILLS_REG.read_text(encoding="utf-8"))
    skills = reg["skills"]
    errors, warnings = check_contract(caps, skills, prose)
    block = json.loads(JSON_BLOCK.search(REG_MD.read_text(encoding="utf-8")).group(1))
    errors += check_drift_fields(caps, *load_drift_tables(), ignore=block.get("mcp_ignore"))

    for w in warnings:
        print(f"  ⚠ {w}", file=sys.stderr)
    if errors:
        print(f"✗ capability contract: {len(errors)} error(s)", file=sys.stderr)
        for e in errors:
            print(f"    {e}", file=sys.stderr)
        return 1
    print(f"✓ capabilities ok — {len(caps)} capabilities, "
          f"{sum(len(s.get('requires', []) or []) for s in skills.values())} skill requirement(s) wired")
    return 0


if __name__ == "__main__":
    sys.exit(main())
