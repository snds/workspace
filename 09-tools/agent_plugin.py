#!/usr/bin/env python3
"""
agent_plugin.py — the Agent Plugins engine: write, check, and translate one portable plugin package.

The portable package follows Agent Plugins (https://agent-plugins.org/specification). Claude Code
does not read that format yet, so `claude` writes a Claude Code copy from a package by rule, with no
agent in the loop. Both copies come from one package, so neither is a hand-kept fork.

  check DIR [--json]
      Check an Agent Plugins package against the spec version its plugin.json names: the closed
      manifest fields, the name rules, mcp.json, extension namespaces, path containment, and every
      skills/<name>/SKILL.md against the Agent Skills frontmatter rules. Exit 1 on any finding.

  claude --from DIR --out PLUGIN_DIR [--marketplace-out DIR]
      Write the Claude Code copy of a package: .claude-plugin/plugin.json, skills/ (with Claude's own
      SKILL.md keys put back from the design.snds.claude-code extension), and .mcp.json (with
      ${PLUGIN_ROOT}/${PLUGIN_DATA} renamed to Claude's variables), unless the extension says Claude
      Code gets its MCP servers elsewhere. --marketplace-out also writes a one-plugin marketplace.json.
      Refuses a non-empty PLUGIN_DIR that this tool did not write.

  --self-test
      Exercises check and claude in a temporary folder, and confirms the field lists here still match
      the schemas kept in 02-shared-references/agent-plugins/.

No arguments (or --help) prints this help and touches nothing. Writing a package from the workspace's
03-skills is build-local-skill-plugin.py's job (--agent-plugin and --plugin); this module is the
format engine it calls, and it works on any package, not only the workspace's own.

Exit 0 ok · 1 findings or refused · 2 usage error. No network, no new dependencies.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent
SCHEMA_DIR_REL = "02-shared-references/agent-plugins"

# --- The format (from the spec text; --self-test checks these against the kept schemas) -----------

SCHEMA_BASE = "https://agent-plugins.org/schemas"
# 1.0.0 is what shipping clients read today (VS Code, Copilot CLI). 1.1.0 added displayName,
# privacyPolicyUrl, termsOfServiceUrl and hooks.json. A client rejects a version it doesn't know.
DEFAULT_SPEC = "1.0.0"
MANIFEST_FIELDS = {
    "1.0.0": ("$schema", "name", "version", "description", "author", "homepage", "repository",
              "license", "keywords", "extensions"),
    "1.1.0": ("$schema", "name", "displayName", "version", "description", "author", "homepage",
              "repository", "license", "privacyPolicyUrl", "termsOfServiceUrl", "keywords", "extensions"),
}
AUTHOR_FIELDS = ("name", "email", "url")
NAME_RE = re.compile(r"^(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$")
NAMESPACE_RE = re.compile(r"^[a-z0-9-]+(?:\.[a-z0-9-]+)+$")  # reverse-domain, e.g. design.snds.claude-code
MCP_VARIANTS = {
    "stdio": {"type", "command", "args", "env", "cwd"},
    "streamable-http": {"type", "url", "headers"},
    "sse": {"type", "url", "headers"},
}
MCP_VARIANTS_EXT = {"1.0.0": False, "1.1.0": True}  # 1.1.0 allows per-server `extensions`
RESERVED_ENV = ("PLUGIN_ROOT", "PLUGIN_DATA")
CWD_RE = re.compile(r"^(?:\./|\$\{PLUGIN_ROOT\}(?:/|$)|\$\{PLUGIN_DATA\}(?:/|$))")

# Agent Skills (https://agentskills.io/specification): the only top-level SKILL.md keys.
SKILL_KEYS = ("name", "description", "license", "compatibility", "metadata", "allowed-tools")
SKILL_NAME_RE = re.compile(r"^(?!.*--)[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$")
SKILL_DESC_MAX, SKILL_COMPAT_MAX, SKILL_NAME_MAX = 1024, 500, 64

# --- Claude Code's side -----------------------------------------------------------------------------

# Our own extension namespace (snds.design, reversed). It holds what only the Claude copy needs.
CLAUDE_NS = "design.snds.claude-code"
CLAUDE_FRONTMATTER_REL = f"{CLAUDE_NS}/skill-frontmatter.json"
# SKILL.md keys Claude Code reads that Agent Skills does not allow at the top level. The skill field
# contract keeps the declared list in CLIENT_KEYS_REL; this tuple is the fallback until that file lands.
CLIENT_KEYS_REL = "02-shared-references/skill-client-keys.json"
_FALLBACK_CLAUDE_KEYS = ("argument-hint", "disable-model-invocation", "user-invocable", "model",
                         "context", "agent", "hooks", "when_to_use")


def _export_keys(root: Path, export: str) -> tuple[str, ...]:
    """client_keys entries of the shared client-keys file (skill field contract 3.0) whose `export`
    hint is `export` ("claude-copy" or "drop"); () when the file is absent or unreadable."""
    try:
        data = json.loads((root / CLIENT_KEYS_REL).read_text(encoding="utf-8"))
        return tuple(k for k, v in data["client_keys"].items()
                     if isinstance(v, dict) and v.get("export") == export)
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return ()


def _claude_keys_from(root: Path) -> tuple[str, ...]:
    """Claude Code's keys: the file's "claude-copy" entries, else the built-in list."""
    return _export_keys(root, "claude-copy") or _FALLBACK_CLAUDE_KEYS


CLAUDE_SKILL_KEYS = _claude_keys_from(WORKSPACE_ROOT)
DROP_KEYS = _export_keys(WORKSPACE_ROOT, "drop")  # client keys no export carries (Obsidian's aliases)
# .claude-plugin/plugin.json keeps these from the portable manifest; $schema and extensions are ours.
CLAUDE_MANIFEST_KEEP = ("name", "displayName", "version", "description", "author", "homepage",
                        "repository", "license", "keywords", "privacyPolicyUrl", "termsOfServiceUrl")
CLAUDE_VARS = {"${PLUGIN_ROOT}": "${CLAUDE_PLUGIN_ROOT}", "${PLUGIN_DATA}": "${CLAUDE_PLUGIN_DATA}"}
CLAUDE_MCP_TYPE = {"stdio": "stdio", "streamable-http": "http", "sse": "sse"}
CLAUDE_STAMP = "generated-by: 09-tools/agent_plugin.py claude"  # in .claude-plugin/plugin.json metadata

EXIT_OK, EXIT_FAIL, EXIT_USAGE = 0, 1, 2


def schema_url(kind: str, spec: str = DEFAULT_SPEC) -> str:
    return f"{SCHEMA_BASE}/{spec}/{kind}.schema.json"


def spec_of(url: object, kind: str) -> str | None:
    for spec in MANIFEST_FIELDS:
        if url == schema_url(kind, spec):
            return spec
    return None


# --- SKILL.md frontmatter (line-based: no YAML library, so it runs anywhere python3 does) ----------

FM_RE = re.compile(r"^---\n(.*?)\n---[ \t]*\n", re.S)
KEY_RE = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9_.-]*):(?:\s|$)")


def split_frontmatter(text: str) -> tuple[list[tuple[str, list[str]]], str] | None:
    """[(key, lines of its block)], body — or None when there is no frontmatter. A block is the key's
    line plus the indented, blank, or comment lines under it."""
    m = FM_RE.match(text)
    if not m:
        return None
    blocks: list[tuple[str, list[str]]] = []
    for line in m.group(1).split("\n"):
        km = KEY_RE.match(line)
        if km:
            blocks.append((km.group(1), [line]))
        elif blocks:
            blocks[-1][1].append(line)
        elif line.strip() and not line.lstrip().startswith("#"):
            blocks.append(("", [line]))  # stray text before any key: kept so check() can name it
    return blocks, text[m.end():]


def _scalar(block: list[str]) -> str:
    """A one-key block's value, folded to one line (plain, quoted, or a >/| block)."""
    first = block[0].split(":", 1)[1].strip()
    if first in (">", "|", ">-", "|-", ">+", "|+"):
        parts = [ln.strip() for ln in block[1:] if ln.strip()]
        return (" " if first.startswith(">") else "\n").join(parts)
    rest = " ".join(ln.strip() for ln in block[1:] if ln.strip())
    value = (first + (" " + rest if rest else "")).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def _stringify_metadata(block: list[str]) -> list[str]:
    """Agent Skills metadata is a map of string to string. Quote each plain `  key: value` line, so
    `hub: true` stays the string "true". Nested maps are left alone; check() reports them."""
    out = [block[0]]
    for ln in block[1:]:
        m = re.match(r"^(\s+)([^\s:#][^:]*):\s+(.+?)\s*$", ln)
        if m and m.group(1) and not m.group(3).startswith(("\"", "'", "|", ">", "[", "{", "#")):
            out.append(f"{m.group(1)}{m.group(2)}: {json.dumps(m.group(3), ensure_ascii=False)}")
        else:
            out.append(ln)
    return out


def clean_skill(text: str) -> tuple[str, dict[str, str], list[str]]:
    """(spec-clean SKILL.md, {Claude key: its raw block}, [dropped keys]). The body is untouched."""
    parts = split_frontmatter(text)
    if parts is None:
        return text, {}, []
    blocks, body = parts
    keep, claude, dropped = [], {}, []
    for key, block in blocks:
        if key in SKILL_KEYS:
            keep.extend(_stringify_metadata(block) if key == "metadata" else block)
        elif key in CLAUDE_SKILL_KEYS:
            claude[key] = "\n".join(block).rstrip()
        else:
            dropped.append(key)
    while keep and not keep[-1].strip():
        keep.pop()
    return "---\n" + "\n".join(keep) + "\n---\n" + body, claude, dropped


def restore_claude_keys(text: str, claude: dict[str, str]) -> str:
    """Put Claude's own keys back before the closing `---` of a cleaned SKILL.md."""
    m = FM_RE.match(text)
    if not m or not claude:
        return text
    extra = "\n".join(claude[k] for k in CLAUDE_SKILL_KEYS if k in claude)
    return "---\n" + m.group(1) + "\n" + extra + "\n---\n" + text[m.end():]


def check_skill(skill_dir: Path, rel: str) -> list[str]:
    """Agent Skills frontmatter rules for one skills/<name>/SKILL.md."""
    path = skill_dir / "SKILL.md"
    text = path.read_text(encoding="utf-8", errors="replace")
    parts = split_frontmatter(text)
    if parts is None:
        return [f"{rel}: no frontmatter"]
    blocks, _ = parts
    errs = []
    keys = [k for k, _ in blocks]
    for k in keys:
        if k not in SKILL_KEYS:
            errs.append(f"{rel}: `{k or '(text)'}` is not an Agent Skills field "
                        f"(allowed: {', '.join(SKILL_KEYS)}) — clients skip this skill")
    for k in {k for k in keys if keys.count(k) > 1}:
        errs.append(f"{rel}: `{k}` appears more than once")
    vals = {k: b for k, b in blocks}
    name = _scalar(vals["name"]) if "name" in vals else ""
    if not name:
        errs.append(f"{rel}: missing `name`")
    else:
        if len(name) > SKILL_NAME_MAX or not SKILL_NAME_RE.match(name):
            errs.append(f"{rel}: name `{name}` breaks the Agent Skills name rules")
        if name != skill_dir.name:
            errs.append(f"{rel}: name `{name}` must match its folder `{skill_dir.name}`")
    desc = _scalar(vals["description"]) if "description" in vals else ""
    if not desc.strip():
        errs.append(f"{rel}: missing `description`")
    elif len(desc) > SKILL_DESC_MAX:
        errs.append(f"{rel}: description is {len(desc)} characters (max {SKILL_DESC_MAX})")
    if "compatibility" in vals and len(_scalar(vals["compatibility"])) > SKILL_COMPAT_MAX:
        errs.append(f"{rel}: compatibility is over {SKILL_COMPAT_MAX} characters")
    if "metadata" in vals:
        kids = [ln for ln in vals["metadata"][1:] if ln.strip() and not ln.lstrip().startswith("#")]
        indent = {len(ln) - len(ln.lstrip()) for ln in kids}
        inline = vals["metadata"][0].split(":", 1)[1].strip()
        flat = len(indent) <= 1 and all(
            (m := re.match(r"^\s+[^\s:#][^:]*:\s+(\S.*)$", ln)) and not m.group(1).startswith(("[", "{", "|", ">"))
            for ln in kids)
        if inline not in ("", "{}") or not flat:
            errs.append(f"{rel}: metadata must be a flat map of strings")
    return errs


# --- check -------------------------------------------------------------------------------------------

def _inside(root: Path, p: Path) -> bool:
    try:
        Path(os.path.realpath(p)).relative_to(os.path.realpath(root))
        return True
    except ValueError:
        return False


def _load_json(path: Path, errs: list[str], rel: str) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errs.append(f"{rel}: not valid JSON ({exc})")
        return None


def _check_extensions(value: object, rel: str, errs: list[str]) -> None:
    if not isinstance(value, dict):
        errs.append(f"{rel}: `extensions` must be an object")
        return
    for ns, v in value.items():
        if not NAMESPACE_RE.match(ns):
            errs.append(f"{rel}: extension namespace `{ns}` is not reverse-domain")
        if not isinstance(v, dict):
            errs.append(f"{rel}: extensions.{ns} must be an object")


def check_mcp(root: Path, spec: str, errs: list[str]) -> None:
    rel = "mcp.json"
    data = _load_json(root / rel, errs, rel)
    if not isinstance(data, dict):
        if data is not None:
            errs.append(f"{rel}: must be a JSON object")
        return
    if spec_of(data.get("$schema"), "mcp") != spec:
        errs.append(f"{rel}: $schema must be {schema_url('mcp', spec)} (the same version as plugin.json)")
    for k in data:
        if k not in ("$schema", "mcpServers"):
            errs.append(f"{rel}: unknown top-level field `{k}`")
    servers = data.get("mcpServers")
    if not isinstance(servers, dict):
        errs.append(f"{rel}: `mcpServers` must be an object")
        return
    for sname, s in servers.items():
        where = f"{rel}: mcpServers.{sname}"
        if not isinstance(s, dict) or s.get("type") not in MCP_VARIANTS:
            errs.append(f"{where}: needs `type` of {', '.join(MCP_VARIANTS)}")
            continue
        allowed = MCP_VARIANTS[s["type"]] | ({"extensions"} if MCP_VARIANTS_EXT[spec] else set())
        for k in s:
            if k not in allowed:
                errs.append(f"{where}: `{k}` is not allowed for type {s['type']}")
        if "extensions" in s and "extensions" in allowed:
            _check_extensions(s["extensions"], where, errs)
        if s["type"] == "stdio":
            cmd = s.get("command")
            if not isinstance(cmd, str) or not cmd:
                errs.append(f"{where}: needs `command`")
            elif cmd.startswith("./"):
                if not _inside(root, root / cmd):
                    errs.append(f"{where}: command escapes the plugin root")
            elif "/" in cmd or "\\" in cmd or " " in cmd or "$" in cmd:
                errs.append(f"{where}: command must be one bare executable name or a ./ path")
            if "args" in s and not (isinstance(s["args"], list) and all(isinstance(a, str) for a in s["args"])):
                errs.append(f"{where}: `args` must be a list of strings")
            env = s.get("env", {})
            if not isinstance(env, dict) or not all(isinstance(v, str) for v in env.values()):
                errs.append(f"{where}: `env` must map names to strings")
            elif any(k.upper() in RESERVED_ENV for k in env):
                errs.append(f"{where}: `env` may not set PLUGIN_ROOT or PLUGIN_DATA")
            if "cwd" in s and not (isinstance(s["cwd"], str) and CWD_RE.match(s["cwd"])):
                errs.append(f"{where}: `cwd` must start with ./, ${{PLUGIN_ROOT}} or ${{PLUGIN_DATA}}")
        else:
            url = s.get("url")
            if not isinstance(url, str) or not re.match(r"^https?://[^/@#\s]+", url) or "#" in url:
                errs.append(f"{where}: `url` must be an absolute http(s) URL without user info or fragment")
            elif url.startswith("http://") and not re.match(r"^http://(localhost|127\.[\d.]+|\[::1\])(:|/|$)", url):
                errs.append(f"{where}: a non-loopback `url` must use https")
            hdr = s.get("headers", {})
            if not isinstance(hdr, dict) or not all(isinstance(v, str) for v in hdr.values()):
                errs.append(f"{where}: `headers` must map names to strings")


def check(root: Path) -> list[str]:
    """Every finding for the package at root, one line each; empty means it conforms."""
    root = Path(root)
    errs: list[str] = []
    mpath = root / "plugin.json"
    if not mpath.is_file() or not _inside(root, mpath):
        return ["plugin.json: missing at the plugin root"]
    data = _load_json(mpath, errs, "plugin.json")
    if not isinstance(data, dict):
        return errs or ["plugin.json: must be a JSON object"]
    spec = spec_of(data.get("$schema"), "plugin")
    if spec is None:
        return errs + [f"plugin.json: $schema must be one of "
                       f"{', '.join(schema_url('plugin', s) for s in MANIFEST_FIELDS)}"]
    for k in data:
        if k not in MANIFEST_FIELDS[spec]:
            errs.append(f"plugin.json: unknown top-level field `{k}` (Agent Plugins {spec} allows only "
                        f"{', '.join(MANIFEST_FIELDS[spec])}; put the rest under extensions)")
    name = data.get("name")
    if not isinstance(name, str) or not (1 <= len(name) <= 64) or not NAME_RE.match(name):
        errs.append(f"plugin.json: name {json.dumps(name)} breaks the name rules")
    for k in ("version", "description", "homepage", "repository", "license", "displayName",
              "privacyPolicyUrl", "termsOfServiceUrl"):
        if k in data and not isinstance(data[k], str):
            errs.append(f"plugin.json: `{k}` must be a string")
    if "keywords" in data and not (isinstance(data["keywords"], list)
                                   and all(isinstance(x, str) for x in data["keywords"])):
        errs.append("plugin.json: `keywords` must be a list of strings")
    if "author" in data:
        a = data["author"]
        if not isinstance(a, dict) or any(k not in AUTHOR_FIELDS or not isinstance(v, str) for k, v in a.items()):
            errs.append("plugin.json: `author` may hold only name, email and url strings")
    if "extensions" in data:
        _check_extensions(data["extensions"], "plugin.json", errs)

    skills = root / "skills"
    if skills.exists():
        if not skills.is_dir() or not _inside(root, skills):
            errs.append("skills: must be a directory inside the plugin root")
        else:
            for d in sorted(skills.iterdir()):
                if (d / "SKILL.md").is_file():
                    if not _inside(root, d / "SKILL.md"):
                        errs.append(f"skills/{d.name}/SKILL.md: resolves outside the plugin root")
                    else:
                        errs.extend(check_skill(d, f"skills/{d.name}/SKILL.md"))
    if (root / "mcp.json").exists():
        if not (root / "mcp.json").is_file():
            errs.append("mcp.json: must be a regular file")
        else:
            check_mcp(root, spec, errs)
    if (root / "hooks.json").exists() and spec == "1.0.0":
        errs.append("hooks.json: hooks are an Agent Plugins 1.1.0 component; 1.0.0 clients ignore it")
    assets = root / "assets"
    if assets.is_dir():
        for p in assets.iterdir():
            if not re.match(r"^icon\.[a-z0-9]+$", p.name) or spec == "1.0.0":
                errs.append(f"assets/{p.name}: assets/ holds only spec-defined files (an icon, from 1.1.0)")
    for p in root.rglob("*"):
        if p.is_symlink() and not _inside(root, p):
            errs.append(f"{p.relative_to(root)}: symlink resolves outside the plugin root")
    return errs


# --- claude ------------------------------------------------------------------------------------------

def _translate(value: object) -> object:
    if isinstance(value, str):
        for a, b in CLAUDE_VARS.items():
            value = value.replace(a, b)
        return value
    if isinstance(value, list):
        return [_translate(v) for v in value]
    if isinstance(value, dict):
        return {k: _translate(v) for k, v in value.items()}
    return value


def claude_manifest(manifest: dict) -> dict:
    out = {k: manifest[k] for k in CLAUDE_MANIFEST_KEEP if k in manifest}
    if isinstance(out.get("author"), dict) and "name" not in out["author"]:
        out.pop("author")  # Claude Code requires author.name when author is present
    out["metadata"] = {"source": "Agent Plugins package", "note": CLAUDE_STAMP}
    return out


def claude_mcp(mcp: dict) -> dict:
    servers = {}
    for name, s in (mcp.get("mcpServers") or {}).items():
        t = CLAUDE_MCP_TYPE.get(s.get("type"))
        if t is None:
            continue
        servers[name] = _translate({**{k: v for k, v in s.items() if k != "extensions"}, "type": t})
    return {"mcpServers": servers}


def _is_ours(plugin_dir: Path) -> bool:
    mf = plugin_dir / ".claude-plugin" / "plugin.json"
    try:
        return CLAUDE_STAMP in json.dumps(json.loads(mf.read_text(encoding="utf-8")).get("metadata", {}))
    except (OSError, ValueError, AttributeError):
        return False


def render_claude(pkg: Path, plugin_dir: Path, marketplace_dir: Path | None = None,
                  marketplace: dict | None = None, owned: bool = False) -> list[str]:
    """Write the Claude Code copy of pkg into plugin_dir. Returns problems; empty means written.
    Clears only plugin_dir's skills/ and .mcp.json, and only in a folder this tool wrote (owned=True:
    the caller vouches that plugin_dir is its own, e.g. a folder an older release wrote unstamped)."""
    problems = check(pkg)
    if problems:
        return ["the package does not conform, so no Claude copy was written:"] + problems
    if plugin_dir.is_symlink() or (plugin_dir / "skills").is_symlink():
        return [f"{plugin_dir}: a symlink; will not write through it"]
    if not owned and plugin_dir.exists() and any(plugin_dir.iterdir()) and not _is_ours(plugin_dir):
        return [f"{plugin_dir}: not empty and not a Claude copy this tool wrote; refusing to touch it"]
    manifest = json.loads((pkg / "plugin.json").read_text(encoding="utf-8"))
    ext = (manifest.get("extensions") or {}).get(CLAUDE_NS, {})
    fm_path = pkg / CLAUDE_FRONTMATTER_REL
    claude_fm = json.loads(fm_path.read_text(encoding="utf-8")) if fm_path.is_file() else {}

    if (plugin_dir / "skills").exists():
        shutil.rmtree(plugin_dir / "skills")
    plugin_dir.mkdir(parents=True, exist_ok=True)
    if (pkg / "skills").is_dir():
        shutil.copytree(pkg / "skills", plugin_dir / "skills", symlinks=False,
                        ignore=shutil.ignore_patterns(".git", "__pycache__"))
        for name, keys in sorted(claude_fm.items()):
            sk = plugin_dir / "skills" / name / "SKILL.md"
            if sk.is_file():
                sk.write_text(restore_claude_keys(sk.read_text(encoding="utf-8"), keys), encoding="utf-8")
    mcp_out = plugin_dir / ".mcp.json"
    if mcp_out.exists():
        mcp_out.unlink()
    if (pkg / "mcp.json").is_file() and ext.get("mcp") != "skip":
        mcp = json.loads((pkg / "mcp.json").read_text(encoding="utf-8"))
        mcp_out.write_text(json.dumps(claude_mcp(mcp), indent=2) + "\n", encoding="utf-8")
    (plugin_dir / ".claude-plugin").mkdir(exist_ok=True)
    (plugin_dir / ".claude-plugin" / "plugin.json").write_text(
        json.dumps(claude_manifest(manifest), indent=2) + "\n", encoding="utf-8")
    if marketplace_dir is not None:
        mk = marketplace or {}
        doc = {
            "$schema": "https://anthropic.com/claude-code/marketplace.schema.json",
            "name": mk.get("name") or ext.get("marketplace") or f"{manifest['name']}-local",
            "description": mk.get("description") or ext.get("marketplaceDescription")
            or manifest.get("description", ""),
            "owner": mk.get("owner") or ({"name": manifest["author"]["name"]}
                                         if isinstance(manifest.get("author"), dict)
                                         and manifest["author"].get("name") else {"name": manifest["name"]}),
            "plugins": [{
                "name": manifest["name"],
                "source": "./" + os.path.relpath(plugin_dir, marketplace_dir).replace(os.sep, "/"),
                "description": ext.get("pluginDescription") or manifest.get("description", ""),
            }],
        }
        (marketplace_dir / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        (marketplace_dir / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    return []


# --- self-test ---------------------------------------------------------------------------------------

def _sample(base: Path, spec: str = DEFAULT_SPEC) -> Path:
    pkg = base / "pkg"
    (pkg / "skills" / "greet").mkdir(parents=True)
    (pkg / CLAUDE_NS).mkdir()
    (pkg / "plugin.json").write_text(json.dumps({
        "$schema": schema_url("plugin", spec), "name": "sample", "version": "1.0.0",
        "author": {"name": "Tester"},
        "extensions": {CLAUDE_NS: {"marketplace": "sample-local"}}}), encoding="utf-8")
    (pkg / "skills" / "greet" / "SKILL.md").write_text(
        "---\nname: greet\ndescription: Greet the user.\nmetadata:\n  hub: \"true\"\n---\n\nHello.\n",
        encoding="utf-8")
    (pkg / CLAUDE_FRONTMATTER_REL).write_text(json.dumps({"greet": {"argument-hint": "argument-hint: \"[who]\""}}),
                                              encoding="utf-8")
    (pkg / "mcp.json").write_text(json.dumps({
        "$schema": schema_url("mcp", spec), "mcpServers": {
            "local": {"type": "stdio", "command": "python3", "args": ["${PLUGIN_ROOT}/s.py"]},
            "remote": {"type": "streamable-http", "url": "https://example.com/mcp"}}}), encoding="utf-8")
    return pkg


def check_skill_text_ok(text: str) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "x"
        d.mkdir()
        (d / "SKILL.md").write_text(text, encoding="utf-8")
        return check_skill(d, "x") == []


def self_test() -> int:
    results: list[tuple[str, bool, str]] = []

    def ok(name: str, cond: bool, detail: str = "") -> None:
        results.append((name, bool(cond), detail))

    # The field lists above against the schemas kept from the spec repo.
    for spec in MANIFEST_FIELDS:
        sdir = WORKSPACE_ROOT / SCHEMA_DIR_REL / spec
        try:
            ps = json.loads((sdir / "plugin.schema.json").read_text(encoding="utf-8"))
            ms = json.loads((sdir / "mcp.schema.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            ok(f"kept {spec} schemas readable", False, str(exc))
            continue
        ok(f"{spec} manifest fields match the schema", set(ps["properties"]) == set(MANIFEST_FIELDS[spec]),
           str(sorted(set(ps["properties"]) ^ set(MANIFEST_FIELDS[spec]))))
        nprop = ps["properties"]["name"]

        def schema_ok(n: str) -> bool:
            return (bool(re.search(nprop["pattern"], n)) and len(n) <= nprop["maxLength"]
                    and not ("not" in nprop and re.search(nprop["not"]["pattern"], n)))
        probes = ["a", "my-plugin", "acme.tools", "lint3r", "My-Plugin", "-start", "has--double",
                  "too.many..dots", "end-", "end.", "a_b", "x" * 64, "x" * 65]
        ok(f"{spec} name rule matches the schema", all(schema_ok(n) == bool(NAME_RE.match(n) and len(n) <= 64)
                                                       for n in probes))
        ok(f"{spec} $schema ids match", ps["properties"]["$schema"]["const"] == schema_url("plugin", spec)
           and ms["properties"]["$schema"]["const"] == schema_url("mcp", spec))
        for t, d in (("stdio", "stdioServer"), ("streamable-http", "streamableHttpServer"), ("sse", "sseServer")):
            want = MCP_VARIANTS[t] | ({"extensions"} if MCP_VARIANTS_EXT[spec] else set())
            ok(f"{spec} mcp {t} fields match", set(ms["$defs"][d]["properties"]) == want)

    # The shared client-keys file (skill field contract 3.0).
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / CLIENT_KEYS_REL
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps({"client_keys": {
            "aliases": {"client": "obsidian", "export": "drop"},
            "argument-hint": {"client": "claude-code", "export": "claude-copy"}}}), encoding="utf-8")
        ok("client-keys file read", _claude_keys_from(Path(tmp)) == ("argument-hint",),
           str(_claude_keys_from(Path(tmp))))
        f.write_text("not json", encoding="utf-8")
        ok("client-keys fallback", _claude_keys_from(Path(tmp)) == _FALLBACK_CLAUDE_KEYS)

    # Frontmatter cleaning.
    raw = ("---\nname: x\ndescription: >-\n  Two\n  lines.\nuser-invocable: true\n"
           "argument-hint: \"[a]\"\ntriggers: [a, b]\nmetadata:\n  hub: true\n  family: figma\n"
           "tier: hub\n---\n\n# Body\n")
    clean, claude, dropped = clean_skill(raw)
    ok("clean keeps spec keys and the body", clean.startswith("---\nname: x\ndescription: >-\n  Two\n")
       and clean.endswith("---\n\n# Body\n"), clean)
    ok("clean quotes metadata values", '  hub: "true"' in clean and '  family: "figma"' in clean, clean)
    ok("clean keeps Claude keys aside", set(claude) == {"user-invocable", "argument-hint"}, str(claude))
    ok("clean lists dropped keys", dropped == ["triggers", "tier"], str(dropped))
    back = restore_claude_keys(clean, claude)
    ok("restore puts Claude keys back", back.endswith("---\n\n# Body\n") and "\nuser-invocable: true\n" in back
       and '\nargument-hint: "[a]"\n' in back and check_skill_text_ok(clean), back)

    with tempfile.TemporaryDirectory(prefix="agent-plugin-selftest-") as tmp:
        base = Path(tmp)
        pkg = _sample(base)
        ok("sample conforms", check(pkg) == [], "; ".join(check(pkg)))

        def broken(mutate) -> list[str]:
            b = base / "b"
            if b.exists():
                shutil.rmtree(b)
            shutil.copytree(pkg, b)
            mutate(b)
            return check(b)

        def edit_json(rel, fn):
            def m(b):
                p = b / rel
                d = json.loads(p.read_text())
                fn(d)
                p.write_text(json.dumps(d))
            return m

        ok("unknown manifest field flagged",
           any("unknown top-level field `skills`" in e for e in broken(edit_json("plugin.json", lambda d: d.update(skills="./x")))))
        ok("1.1.0-only field flagged under 1.0.0",
           any("`displayName`" in e for e in broken(edit_json("plugin.json", lambda d: d.update(displayName="S")))))
        ok("bad name flagged", any("name rules" in e for e in broken(edit_json("plugin.json", lambda d: d.update(name="Bad--Name")))))
        ok("unknown $schema rejects", any("$schema must be" in e for e in broken(edit_json("plugin.json", lambda d: d.update({"$schema": "x"})))))
        ok("author extra field flagged", any("`author`" in e for e in broken(edit_json("plugin.json", lambda d: d.update(author={"name": "a", "x": "y"})))))
        ok("non reverse-domain namespace flagged",
           any("reverse-domain" in e for e in broken(edit_json("plugin.json", lambda d: d.update(extensions={"claude": {}})))))
        ok("mcp version mismatch flagged", any("same version" in e for e in broken(
            edit_json("mcp.json", lambda d: d.update({"$schema": schema_url("mcp", "1.1.0")})))))
        ok("mcp shell-string command flagged", any("one bare executable" in e for e in broken(
            edit_json("mcp.json", lambda d: d["mcpServers"]["local"].update(command="python3 s.py")))))
        ok("mcp reserved env flagged", any("PLUGIN_ROOT" in e for e in broken(
            edit_json("mcp.json", lambda d: d["mcpServers"]["local"].update(env={"PLUGIN_ROOT": "/x"})))))
        ok("mcp http url flagged", any("https" in e for e in broken(
            edit_json("mcp.json", lambda d: d["mcpServers"]["remote"].update(url="http://example.com/mcp")))))
        ok("mcp cross-variant field flagged", any("`url` is not allowed" in e for e in broken(
            edit_json("mcp.json", lambda d: d["mcpServers"]["local"].update(url="https://x")))))
        sk = "skills/greet/SKILL.md"

        def skill_text(t):
            return lambda b: (b / sk).write_text(t)
        ok("custom skill key flagged", any("`tier` is not an Agent Skills field" in e for e in broken(
            skill_text("---\nname: greet\ndescription: Hi.\ntier: hub\n---\n"))))
        ok("skill name must match folder", any("must match its folder" in e for e in broken(
            skill_text("---\nname: other\ndescription: Hi.\n---\n"))))
        ok("long description flagged", any("characters (max 1024)" in e for e in broken(
            skill_text("---\nname: greet\ndescription: " + "x" * 1025 + "\n---\n"))))
        ok("nested metadata flagged", any("flat map" in e for e in broken(
            skill_text("---\nname: greet\ndescription: Hi.\nmetadata:\n  a:\n    b: c\n---\n"))))

        # The Claude copy.
        mk = base / "market"
        out = mk / "sample"
        probs = render_claude(pkg, out, mk)
        ok("claude copy written", probs == [], "; ".join(probs))
        man = json.loads((out / ".claude-plugin" / "plugin.json").read_text()) if not probs else {}
        ok("claude manifest drops $schema and extensions", "$schema" not in man and "extensions" not in man
           and man.get("name") == "sample", str(man))
        sktext = (out / "skills" / "greet" / "SKILL.md").read_text() if not probs else ""
        ok("claude skill gets its keys back", 'argument-hint: "[a]"' not in sktext
           and 'argument-hint: "[who]"' in sktext, sktext)
        mcp = json.loads((out / ".mcp.json").read_text()) if (out / ".mcp.json").is_file() else {}
        ok("claude mcp renames variables and types",
           mcp.get("mcpServers", {}).get("local", {}).get("args") == ["${CLAUDE_PLUGIN_ROOT}/s.py"]
           and mcp["mcpServers"]["remote"]["type"] == "http", str(mcp))
        market = json.loads((mk / ".claude-plugin" / "marketplace.json").read_text()) if not probs else {}
        ok("marketplace names the plugin", market.get("name") == "sample-local"
           and market["plugins"][0]["source"] == "./sample", str(market))
        man_ext = json.loads((pkg / "plugin.json").read_text())
        man_ext["extensions"][CLAUDE_NS]["mcp"] = "skip"
        (pkg / "plugin.json").write_text(json.dumps(man_ext))
        ok("mcp skip honoured", render_claude(pkg, out, mk) == [] and not (out / ".mcp.json").exists())
        stranger = base / "stranger"
        stranger.mkdir()
        (stranger / "mine.txt").write_text("keep")
        ok("refuses a folder it did not write", render_claude(pkg, stranger) != []
           and (stranger / "mine.txt").read_text() == "keep")
        bad = base / "bad"
        shutil.copytree(pkg, bad)
        (bad / "plugin.json").write_text("{}")
        ok("refuses a package that does not conform", render_claude(bad, base / "o2") != []
           and not (base / "o2").exists())

    failed = [r for r in results if not r[1]]
    for name, passed, detail in results:
        print(f"  {'✓' if passed else '✗'} {name}" + ("" if passed or not detail else f" — {detail[:300]}"))
    print(f"agent_plugin self-test: {len(results) - len(failed)}/{len(results)} passed")
    return EXIT_FAIL if failed else EXIT_OK


# --- CLI -----------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    p = argparse.ArgumentParser(prog="agent_plugin.py", description=__doc__.split("\n\n", 1)[1],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--self-test", action="store_true")
    sub = p.add_subparsers(dest="cmd")
    c = sub.add_parser("check", help="check an Agent Plugins package")
    c.add_argument("dir")
    c.add_argument("--json", action="store_true")
    w = sub.add_parser("claude", help="write the Claude Code copy of a package")
    w.add_argument("--from", dest="src", required=True)
    w.add_argument("--out", required=True)
    w.add_argument("--marketplace-out")
    if not argv:
        p.print_help()
        return EXIT_OK
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.cmd == "check":
        errs = check(Path(args.dir))
        if args.json:
            print(json.dumps({"dir": args.dir, "ok": not errs, "findings": errs}, indent=2))
        else:
            for e in errs:
                print(f"  ✗ {e}", file=sys.stderr)
            print(f"agent_plugin check: {'OK' if not errs else f'{len(errs)} finding(s)'} — {args.dir}")
        return EXIT_FAIL if errs else EXIT_OK
    if args.cmd == "claude":
        probs = render_claude(Path(args.src), Path(args.out).absolute(),
                              Path(args.marketplace_out).absolute() if args.marketplace_out else None)
        for e in probs:
            print(f"  ✗ {e}", file=sys.stderr)
        if not probs:
            print(f"wrote Claude Code copy {args.out}")
        return EXIT_FAIL if probs else EXIT_OK
    p.print_help()
    return EXIT_USAGE


if __name__ == "__main__":
    raise SystemExit(main())
