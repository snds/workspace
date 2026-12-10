#!/usr/bin/env python3
"""design-harness.py — the one design harness for every project (ux, ds, ops), phase 1.

The workspace owns the policy (02-shared-references/design-harness/design-harness.json): gates
C0, P0 to P2 and G0 to G8, every checklist ID bound to one gate, the artifact contracts, the
cross-harness triggers and routines. A project carries only wiring. Spec:
https://claude.ai/artifact/WoifbL27Apu9t1xHvGwjLE

Phase 1 is read-only evaluation. It runs the structured checks whose policy `runner` is
`evaluator` and reports every other check as `not-run`. Rendering, linting and walkthroughs come
in phase 2. Enforcement is warn-only until the policy's `enforcement.until` date.

Usage:
  python3 09-tools/design-harness.py check
  python3 09-tools/design-harness.py wire     PROJECT [--write]
  python3 09-tools/design-harness.py context  PROJECT [--write]
  python3 09-tools/design-harness.py census   PROJECT [--json]
  python3 09-tools/design-harness.py evaluate PROJECT [--json] [--write]
  python3 09-tools/design-harness.py plan     PROJECT [--json]
  python3 09-tools/design-harness.py status   PROJECT
  python3 09-tools/design-harness.py render   PROJECT [--write]
  python3 09-tools/design-harness.py run      PROJECT [--only SCRIPT...] [--timeout S]
  python3 09-tools/design-harness.py call HARNESS.ROUTINE --project PROJECT --subject ID
                                        --from CHECK [--need ARTIFACT] [--blocking]
  python3 09-tools/design-harness.py --self-test

PROJECT is a folder, or a git URL (cloned read-only into the user cache).
`--profile P` is a what-if for tests: it can only make the profile stricter.

Writes happen only with --write (and `call`), and only inside the project's results folder,
or its wiring file in a personal repo. Under an employer or unknown profile the results folder
is added to .git/info/exclude, so nothing is ever committed there, and no workspace content is
copied in. The harness says what each step checks, never which agent or model runs it.

Exit: 0 ok (always, while warn-only) · 1 a blocking gate failed after `until`, or `check`
failed · 2 usage or unreadable input.
Stdlib only (PyYAML is used when present; a small YAML-subset reader otherwise).
"""

from __future__ import annotations

import argparse
import datetime as _dt
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from typing import Any

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
POLICY_DIR = ROOT / "02-shared-references" / "design-harness"
POLICY_PATH = POLICY_DIR / "design-harness.json"
TEMPLATES = POLICY_DIR / "templates"
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", ".next", "__pycache__", ".turbo", "coverage"}
# Test data, not the project's own work: a fixture persona or sitemap must never pass for the real one.
# A project lists more in its wiring's `ignore` (Synapse's test workspaces live in corpus/).
FIXTURE_DIRS = {"fixtures", "__fixtures__", "testdata", "test-data", "__snapshots__"}
INTENT_PARTS = ("outcomes", "principles", "non_goals", "constraints")


def concept_print(concept: Any) -> str:
    """A short fingerprint of the concept: what the project is and isn't. A person's confirmation records it,
    so a later change to the concept shows the rest of the intent needs another look."""
    return hashlib.sha256(json.dumps(concept or {}, sort_keys=True, default=str).encode()).hexdigest()[:12]
CONTEXT_SECTIONS = ("Purpose", "Users and roles", "Jobs", "Constraints", "Decisions", "In flight", "Conflicts")
STRICT = {"commit": 0, "local-only": 1}
TODAY = _dt.date.today()


# ---------------------------------------------------------------- YAML (subset) and frontmatter

def _scalar(text: str) -> Any:
    t = text.strip()
    if t == "" or t in ("~", "null", "Null", "NULL"):
        return None
    if t in ("true", "True"):
        return True
    if t in ("false", "False"):
        return False
    if len(t) > 1 and t.startswith("'") and t.endswith("'"):
        return t[1:-1].replace("''", "'")
    if len(t) > 1 and t.startswith('"') and t.endswith('"'):
        return re.sub(r'\\(["\\])', r"\1", t[1:-1])
    if t.startswith("[") and t.endswith("]"):
        inner = t[1:-1].strip()
        return [] if not inner else [_scalar(p) for p in _split_flow(inner)]
    if t.startswith("{") and t.endswith("}"):
        out = {}
        for p in _split_flow(t[1:-1]):
            k, _, v = p.partition(":")
            out[k.strip()] = _scalar(v)
        return out
    if re.fullmatch(r"-?\d+", t):
        return int(t)
    if re.fullmatch(r"-?\d+\.\d+", t):
        return float(t)
    return t


def _split_flow(s: str) -> list[str]:
    parts, depth, cur, quote = [], 0, "", ""
    for ch in s:
        if quote:
            cur += ch
            quote = "" if ch == quote else quote
            continue
        if ch in "\"'":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
            continue
        cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _strip_comment(line: str) -> str:
    quote = ""
    for i, ch in enumerate(line):
        if quote:
            if quote == '"' and ch == '"' and line[i - 1] == "\\":
                continue        # an escaped quote inside a double-quoted string
            quote = "" if ch == quote else quote
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i].rstrip()
    return line.rstrip()


def yaml_subset(text: str) -> Any:
    """Block mappings, block sequences (of scalars or mappings), flow lists and maps, comments.
    No anchors, tags or multi-line scalars: the templates never need them."""
    lines = []
    for raw in text.splitlines():
        if raw.strip() in ("---", "...") and not lines:
            continue
        line = _strip_comment(raw)
        if line.strip():
            lines.append((len(line) - len(line.lstrip(" ")), line.strip()))
    pos = 0

    def block(indent: int) -> Any:
        nonlocal pos
        if pos >= len(lines):
            return None
        if lines[pos][1].startswith("- ") or lines[pos][1] == "-":
            seq = []
            while pos < len(lines) and lines[pos][0] == indent and (lines[pos][1].startswith("- ") or lines[pos][1] == "-"):
                item = lines[pos][1][1:].strip()
                pos += 1
                if not item:
                    seq.append(block(lines[pos][0]) if pos < len(lines) and lines[pos][0] > indent else None)
                elif re.match(r"^[^\[{\"'][^:]*:(\s|$)", item):
                    # A mapping that starts on the dash line: continue it at the item's own indent.
                    lines.insert(pos, (indent + 2, item))
                    seq.append(block(indent + 2))
                else:
                    seq.append(_scalar(item))
            return seq
        mapping: dict = {}
        while pos < len(lines) and lines[pos][0] == indent and not lines[pos][1].startswith("- "):
            key, _, rest = lines[pos][1].partition(":")
            pos += 1
            key = key.strip().strip("\"'")
            if rest.strip():
                mapping[key] = _scalar(rest)
            elif pos < len(lines) and (lines[pos][0] > indent or (lines[pos][0] == indent and lines[pos][1].startswith("- "))):
                mapping[key] = block(lines[pos][0])
            else:
                mapping[key] = None
        return mapping

    return block(lines[0][0]) if lines else None


def load_yaml(text: str) -> Any:
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except ImportError:
        return yaml_subset(text)


def frontmatter(text: str) -> dict | None:
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    data = load_yaml(text[3:end])
    return data if isinstance(data, dict) else None


def _read_yaml(path: Path) -> Any:
    try:
        return load_yaml(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"__error__": str(exc)}
    except Exception as exc:  # noqa: BLE001  a malformed file is a finding, not a crash
        return {"__error__": f"unreadable YAML: {exc}"}


def _empty(v: Any) -> bool:
    if v is None:
        return True
    if isinstance(v, str):
        return v.strip().lower() in ("", "tbd", "todo", "?", "...", "n/a")
    if isinstance(v, (list, dict)):
        return len(v) == 0
    return False


# ---------------------------------------------------------------- policy

def load_policy(path: Path = POLICY_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check_policy(policy: dict) -> list[str]:
    errs: list[str] = []
    harnesses = set(policy.get("harnesses", {}))
    tags = set(policy.get("tags", {}))
    gates = {g["id"]: g for g in policy.get("gates", [])}
    for g in gates.values():
        for n in g.get("needs", []):
            if n not in gates:
                errs.append(f"gate {g['id']} needs unknown gate {n}")
    seen: set[str] = set()
    for c in policy.get("checks", []):
        for cid in [c["id"], *c.get("aliases", [])]:
            if cid in seen:
                errs.append(f"check id {cid} bound twice")
            seen.add(cid)
        if c.get("gate") not in gates:
            errs.append(f"check {c['id']} bound to unknown gate {c.get('gate')}")
        if c.get("harness") not in harnesses:
            errs.append(f"check {c['id']} names unknown harness {c.get('harness')}")
        if c.get("tag") not in tags:
            errs.append(f"check {c['id']} has unknown tag {c.get('tag')}")
        if c.get("runner") not in ("evaluator", "phase-2"):
            errs.append(f"check {c['id']} has unknown runner {c.get('runner')}")
    routines = {f"{h}.{r}" for h, rs in policy.get("routines", {}).items() for r in rs}
    for h in policy.get("routines", {}):
        if h not in harnesses:
            errs.append(f"routines for unknown harness {h}")
    artifacts = set(policy.get("artifacts", {}))
    for t in policy.get("triggers", []):
        if t["check"] not in seen and t["check"] not in gates and t["check"] != "SPEC":
            errs.append(f"trigger {t['id']} names unknown check {t['check']}")
        for call in [t["call"], *t.get("then", [])]:
            if call not in routines:
                errs.append(f"trigger {t['id']} calls unknown routine {call}")
        if t["need"].split(" or ")[0] not in artifacts:
            errs.append(f"trigger {t['id']} needs unknown artifact {t['need']}")
    for cid, eq in (policy.get("equivalents") or {}).items():
        if cid.startswith("$"):
            continue
        if cid not in seen:
            errs.append(f"equivalents name unknown check {cid}")
        if eq.get("call") not in routines:
            errs.append(f"equivalents for {cid} call unknown routine {eq.get('call')}")
        if eq.get("need") not in artifacts:
            errs.append(f"equivalents for {cid} need unknown artifact {eq.get('need')}")
    for name, pat in policy.get("id_patterns", {}).items():
        try:
            re.compile(pat)
        except re.error as exc:
            errs.append(f"id pattern {name}: {exc}")
    mode = policy.get("enforcement", {}).get("mode")
    if mode not in ("warn", "block"):
        errs.append(f"enforcement.mode must be warn or block, not {mode}")
    try:
        _dt.date.fromisoformat(policy.get("enforcement", {}).get("until", ""))
    except ValueError:
        errs.append("enforcement.until must be an ISO date")
    return errs


def blocking_now(policy: dict, today: _dt.date = TODAY) -> bool:
    enf = policy.get("enforcement", {})
    if enf.get("mode") == "block":
        return True
    return today > _dt.date.fromisoformat(enf.get("until", "1970-01-01"))


# ---------------------------------------------------------------- project and wiring

def resolve_project(arg: str, *, clone: bool = True) -> Path:
    if re.match(r"^(https?://|git@|ssh://)", arg):
        if not clone:
            raise SystemExit(2)
        name = re.sub(r"\.git$", "", arg.rstrip("/").split("/")[-1].split(":")[-1]) or "repo"
        cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "design-harness" / "clones" / name
        if cache.exists():
            subprocess.run(["git", "-C", str(cache), "fetch", "--depth", "50", "-q"], check=False)
            subprocess.run(["git", "-C", str(cache), "reset", "--hard", "-q", "FETCH_HEAD"], check=False)
        else:
            cache.parent.mkdir(parents=True, exist_ok=True)
            r = subprocess.run(["git", "clone", "--depth", "50", "-q", arg, str(cache)], check=False)
            if r.returncode != 0:
                print(f"design-harness: clone failed for {arg}", file=sys.stderr)
                raise SystemExit(2)
        return cache
    p = Path(arg).expanduser().resolve()
    if not p.is_dir():
        print(f"design-harness: not a folder: {arg}", file=sys.stderr)
        raise SystemExit(2)
    return p


def resolve_profile(project: Path, policy: dict, override: str | None) -> tuple[str, str]:
    """(profile, write class). Unknown resolves to the most restrictive class."""
    profile = "unknown"
    try:
        r = subprocess.run([sys.executable, str(TOOLS / "profile_resolve.py"), "repo", str(project), "--json"],
                           capture_output=True, text=True, timeout=30, check=False)
        if r.stdout.strip():
            profile = json.loads(r.stdout).get("profile") or "unknown"
    except (OSError, ValueError, subprocess.TimeoutExpired):
        profile = "unknown"
    classes = policy["profiles"]
    cls = classes.get(profile, "local-only")
    if override:
        ocls = classes.get(override, "local-only")
        if STRICT[ocls] >= STRICT[cls]:  # a what-if may only tighten
            profile, cls = override, ocls
    return profile, cls


def load_wiring(project: Path, policy: dict) -> dict:
    d = policy["defaults"]
    w = {"design_dir": d["design_dir"], "results_dir": d["results_dir"],
         "tokens": ["**/tokens/**/*.json", "**/*.tokens.json"],
         "contracts": ["**/*.contract.json", "**/*.contract.yaml", "**/contracts/**/*.json"],
         "stories": ["**/*.stories.*"], "routes": [], "app_url": None, "start": None, "figma": [], "upstream_ds": [], "tokens_exclude": [], "ignore": [], "runs": {}}
    for cand in (project / d["wiring_file"], project / d["results_dir"] / "wiring.json"):
        if cand.is_file():
            try:
                w.update(json.loads(cand.read_text(encoding="utf-8")))
                w["__source__"] = str(cand.relative_to(project))
            except ValueError as exc:
                w["__error__"] = f"{cand.name}: {exc}"
            break
    return w


def _walk(project: Path, patterns: list[str], limit: int = 400, ignore: list[str] | tuple = ()) -> list[Path]:
    out: list[Path] = []
    drop = [str(x).strip("/").removesuffix("/**") for x in ignore]
    for dirpath, dirnames, filenames in os.walk(project):
        rel_dir = Path(dirpath).relative_to(project)
        dirnames[:] = [x for x in dirnames if x not in SKIP_DIRS and x not in FIXTURE_DIRS
                       and not any(fnmatch.fnmatch((rel_dir / x).as_posix(), d) for d in drop)]
        for f in filenames:
            rel = (rel_dir / f).as_posix()
            if any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(rel, p.replace("**/", "")) for p in patterns):
                out.append(Path(dirpath) / f)
                if len(out) >= limit:
                    return out
    return sorted(out)


def _package_jsons(project: Path) -> list[Path]:
    return [p for p in _walk(project, ["package.json", "**/package.json"], limit=60)
            if "vendor" not in p.relative_to(project).parts]


def _deps(project: Path) -> set[str]:
    out: set[str] = set()
    for p in _package_jsons(project):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for k in ("dependencies", "devDependencies", "peerDependencies"):
            out |= set((data.get(k) or {}).keys())
    return out


def existing_runners(project: Path, policy: dict) -> dict[str, list[str]]:
    """Gate -> package.json scripts that already do that gate's job (`app:script`)."""
    pats = {g: re.compile(rf"(^|[:_\-/]|\b)({rx})", re.I) for g, rx in policy.get("existing_runners", {}).items()
            if not g.startswith("$")}
    out: dict[str, list[str]] = {}
    for p in _package_jsons(project):
        try:
            scripts = json.loads(p.read_text(encoding="utf-8")).get("scripts") or {}
        except (OSError, ValueError):
            continue
        where = p.parent.relative_to(project).as_posix()
        for name in scripts:
            if name in ("check", "test", "build", "dev", "preview", "typecheck"):
                continue
            for g, rx in pats.items():
                if rx.search(name):
                    out.setdefault(g, []).append(f"{'' if where == '.' else where + ':'}{name}")
    return {g: sorted(set(v)) for g, v in sorted(out.items())}


def equivalents(project: Path, policy: dict, check: str, results_dir: str, ignore: list[str] | tuple = ()) -> list[str]:
    """Existing work in the project's own form that a missing harness artifact can be adopted from."""
    spec = (policy.get("equivalents") or {}).get(check)
    if not spec:
        return []
    found = [p.relative_to(project).as_posix() for p in _walk(project, spec.get("files", []), limit=200, ignore=ignore)
             if results_dir not in p.as_posix()]
    if spec.get("css_vars_min"):
        found = [f for f in found if not f.endswith(".css") or
                 len(re.findall(r"^\s*--[\w-]+\s*:", (project / f).read_text(encoding="utf-8", errors="replace"), re.M))
                 >= spec["css_vars_min"]]
    if spec.get("deps"):
        rx = re.compile(spec["deps"])
        found += [f"package {d}" for d in sorted(_deps(project)) if rx.search(d)]
    return found


def package_files(project: Path, spec: str, limit: int = 400) -> list[tuple[str, str]]:
    """Files inside a consumed package, for a wiring entry `pkg:<name>:<glob>`.

    Looks in node_modules/<name>/ first, then in a vendored tarball under the project whose file
    name is the package's npm pack name plus a version (npm pack layout, files under `package/`).
    Returns (label, text) pairs; label is `<name>/<path in package>`."""
    _, name, glob = spec.split(":", 2)
    out: list[tuple[str, str]] = []
    nm = project / "node_modules" / name
    if nm.is_dir():
        for f in sorted(nm.rglob("*")):
            rel = f.relative_to(nm).as_posix()
            if f.is_file() and (fnmatch.fnmatch(rel, glob) or fnmatch.fnmatch(rel, glob.replace("**/", ""))):
                out.append((f"{name}/{rel}", f.read_text(encoding="utf-8", errors="replace")))
                if len(out) >= limit:
                    break
        return out
    stems = {name.lstrip("@").replace("/", "-"), name.split("/")[-1]}  # npm pack names a scoped tarball scope-name-x.y.z
    for dirpath, dirnames, filenames in os.walk(project):
        dirnames[:] = [x for x in dirnames if x not in SKIP_DIRS]
        for fn in sorted(filenames):
            if not (any(re.match(rf"{re.escape(st)}-\d", fn) for st in stems) and fn.endswith((".tgz", ".tar.gz"))):
                continue
            try:
                with tarfile.open(Path(dirpath) / fn, "r:gz") as tar:
                    for m in tar.getmembers():
                        rel = m.name.split("/", 1)[1] if "/" in m.name else m.name
                        if m.isfile() and (fnmatch.fnmatch(rel, glob) or fnmatch.fnmatch(rel, glob.replace("**/", ""))):
                            fh = tar.extractfile(m)  # read in memory only; nothing is written to disk
                            out.append((f"{name}/{rel} (in {fn})", fh.read().decode("utf-8", "replace") if fh else ""))
                            if len(out) >= limit:
                                return out
            except (OSError, tarfile.TarError):
                continue
            return out
    return out


def figma_and_artifact_links(project: Path, limit: int = 20) -> list[str]:
    """Figma files and Claude artifact links named anywhere in the repo's docs and JSON."""
    rx = re.compile(r"figma\.com/(?:design|file|board|proto)/([A-Za-z0-9]{10,})|\"file(?:_?[Kk]ey)?\"\s*:\s*\"([A-Za-z0-9]{22})\b|"
                    r"(claude\.ai/artifact/[A-Za-z0-9]{10,})")
    seen: dict[str, str] = {}
    for p in _walk(project, ["*.md", "**/*.md", "**/*figma*.json", "*.json"], limit=400):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in rx.finditer(text):
            key = f"Figma file {m.group(1) or m.group(2)}" if (m.group(1) or m.group(2)) else m.group(3)
            seen.setdefault(key, p.relative_to(project).as_posix())
            if len(seen) >= limit:
                break
    return [f"{k} (named in `{v}`)" for k, v in seen.items()]


def _exclude_locally(project: Path, results_dir: str) -> None:
    git_dir = project / ".git"
    if not git_dir.is_dir():
        return
    excl = git_dir / "info" / "exclude"
    excl.parent.mkdir(parents=True, exist_ok=True)
    have = excl.read_text(encoding="utf-8") if excl.exists() else ""
    entry = f"/{results_dir.strip('/')}/"
    if entry not in have.splitlines():
        excl.write_text(have + ("" if have.endswith("\n") or not have else "\n") + entry + "\n" + "/.design-harness.json\n",
                        encoding="utf-8")


# ---------------------------------------------------------------- context (step zero, C0)

def context_sources(project: Path, policy: dict) -> dict:
    cs = policy["context_sources"]
    found: dict[str, list[dict]] = {}
    for group in ("repo_docs", "agent_context", "design_sources"):
        items = []
        for p in _walk(project, cs[group], limit=60):
            rel = p.relative_to(project).as_posix()
            first = ""
            try:
                with p.open(encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        s = line.strip().lstrip("#").strip()
                        if s and not s.startswith(("---", "<!--", "{")):
                            first = s[:100]
                            break
            except OSError:
                pass
            items.append({"path": rel, "first_line": first})
        found[group] = items
    found["links"] = figma_and_artifact_links(project)
    found["runners"] = existing_runners(project, policy)
    found["git"] = _git_facts(project)
    found["workspace"] = _workspace_matches(project, found["git"])
    return found


def _git(project: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True, timeout=20, check=False)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _git_facts(project: Path) -> dict:
    if not (project / ".git").exists():
        return {}
    return {"remote": _git(project, "remote", "get-url", "origin"), "branch": _git(project, "branch", "--show-current"),
            "recent": _git(project, "log", "--oneline", "-10").splitlines(),
            "uncommitted": len([x for x in _git(project, "status", "--porcelain").splitlines() if x])}


def _workspace_matches(project: Path, git: dict) -> list[str]:
    """Workspace project folders whose baton or README names this repo (slug or folder name)."""
    keys = {project.name.lower()}
    m = re.search(r"[:/]([^/:]+/[^/]+?)(\.git)?$", git.get("remote") or "")
    if m:
        keys.add(m.group(1).lower())
    hits = []
    projects = ROOT / "07-projects"
    if projects.is_dir() and project.resolve() != ROOT.resolve():
        for d in sorted(projects.iterdir()):
            for f in ("SESSION-STATE.md", "README.md"):
                p = d / f
                if p.is_file():
                    text = p.read_text(encoding="utf-8", errors="replace").lower()
                    if any(re.search(rf"(?<![\w-]){re.escape(k)}(?![\w-])", text) for k in keys if len(k) > 3):
                        hits.append(p.relative_to(ROOT).as_posix())
                        break
    return hits


def render_sources(found: dict) -> str:
    out = []
    labels = {"repo_docs": "Repo docs", "agent_context": "Agent-stored context", "design_sources": "Design sources"}
    for group, label in labels.items():
        out.append(f"### {label}\n")
        items = found.get(group, [])
        out += [f"- `{i['path']}`: {i['first_line']}" for i in items]
        if group == "design_sources":
            out += [f"- {x}" for x in found.get("links", [])]
        if out[-1].endswith("\n") or out[-1].startswith("###"):
            out.append("- none found")
        out.append("")
    out.append("### Existing gate runners\n")
    runners = found.get("runners") or {}
    out += [f"- {g}: {', '.join(v)}" for g, v in runners.items()] or ["- none found"]
    out.append("")
    out.append("### Workspace context\n")
    out += [f"- `{p}`" for p in found.get("workspace", [])] or ["- none found"]
    out.append("")
    g = found.get("git") or {}
    out.append("### Code history\n")
    if g:
        out.append(f"- Branch `{g.get('branch') or '?'}`, {g.get('uncommitted', 0)} uncommitted files")
        out += [f"- `{c}`" for c in g.get("recent", [])[:10]]
    else:
        out.append("- not a git checkout")
    out.append("\n### Live visual state\n\n- Rendering runs in phase 2"
               + ("; the project's own screenshot runner is listed under G4 above" if runners.get("G4") else "")
               + ". List any screenshots or Figma links by hand until then.\n")
    return "\n".join(out)


def write_context(project: Path, results: Path, found: dict) -> Path:
    path = results / "context.md"
    body = render_sources(found)
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        head, sep, _ = text.partition("## Sources found")
        text = (head if sep else text.rstrip() + "\n\n") + "## Sources found\n\n" + body
    else:
        text = (TEMPLATES / "context.md").read_text(encoding="utf-8").rstrip() + "\n\n" + body
    results.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _sections(md: str) -> dict[str, str]:
    out, cur = {}, None
    for line in md.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m.group(1)
            out[cur] = ""
        elif cur:
            out[cur] += line + "\n"
    return {k: re.sub(r"<!--.*?-->", "", v, flags=re.S).strip() for k, v in out.items()}


# ---------------------------------------------------------------- readable briefs (render)
# brief.md frontmatter is for the checks; people need the same facts in words. `render` writes a
# README.md beside each brief (GitHub shows it when the folder opens) and one overview of all screens.
# Both are generated: edit brief.md, then render again. Codes become words; unknown codes stay as written.

RENDER_MARK = "<!-- Generated by design-harness.py render from brief.md. Edit brief.md, not this file. -->"
STATE_WORDS = [("loading", "While it loads"), ("empty", "When there is nothing yet"),
               ("error", "When it can't load"), ("partial", "When only part loads"),
               ("no_permission", "When the person isn't allowed")]
PURPOSE_WORDS = {"operational": "getting work done", "evaluation": "comparing and judging",
                 "reading": "reading and understanding"}


def _md(v: Any) -> str:
    """One table cell or line: no pipes or newlines."""
    return str(v).replace("|", "\\|").replace("\n", " ").strip()


def _humanize(code: str) -> str:
    return re.sub(r"^[A-Z]+-", "", code).replace("-", " ").replace("_", " ").capitalize()


def render_lookups(design: Path) -> dict:
    def items(rel: str, key: str) -> list[dict]:
        p = design / rel
        data = _read_yaml(p) if p.is_file() else None
        return [x for x in ((data or {}).get(key) or []) if isinstance(x, dict) and x.get("id")]
    lk: dict[str, Any] = {
        "jobs": {j["id"]: j for j in items("model/jobs.yaml", "jobs")},
        "roles": {r["id"]: r for r in items("model/roles.yaml", "roles")},
        "objects": {o["id"]: o for o in items("model/objects.yaml", "objects")},
        "nav": {n["id"]: n for n in items("model/sitemap.yaml", "nav")},
        "asm": {a["id"]: a for a in items("assumptions.yaml", "assumptions")},
        "ins": {}, "screens": {}}
    for f in sorted((design / "insights").glob("INS-*.md")):
        fm = frontmatter(f.read_text(encoding="utf-8")) or {}
        if fm.get("id"):
            lk["ins"][str(fm["id"])] = fm
    for d in sorted((design / "screens").glob("SCR-*")):
        fm = frontmatter((d / "brief.md").read_text(encoding="utf-8")) if (d / "brief.md").is_file() else None
        if fm and fm.get("id"):
            lk["screens"][str(fm["id"])] = {"dir": d.name, "fm": fm}
    return lk


def _screen_name(lk: dict, fm: dict) -> tuple[str, str]:
    nav = lk["nav"].get(fm.get("nav") or "", {})
    name = nav.get("label") or (fm.get("required_elements") or [{}])[0].get("heading") or _humanize(str(fm.get("id", "")))
    return str(name), str(nav.get("route") or "")


def _place(lk: dict, code: Any) -> str:
    code = str(code)
    if code in lk["nav"]:
        n = lk["nav"][code]
        return f"{n.get('label', code)} (`{n.get('route', '')}`)" if n.get("route") else str(n.get("label", code))
    for sid, s in lk["screens"].items():
        if sid == code:
            name, route = _screen_name(lk, s["fm"])
            return f"[{name}](../{s['dir']}/README.md)"
    return code


def _role(lk: dict, code: Any) -> str:
    r = lk["roles"].get(str(code), {})
    return str(r.get("label") or _humanize(str(code)))


def _job_sentence(lk: dict, code: Any) -> str:
    j = lk["jobs"].get(str(code))
    if not j:
        return str(code)
    parts = [str(j.get(k, "")).strip().rstrip(".") for k in ("situation", "motivation", "outcome")]
    s = ", ".join(p for p in parts if p)
    return s[:1].upper() + s[1:] + "."


def _source(lk: dict, code: Any) -> str:
    code = str(code)
    if code in lk["ins"]:
        i = lk["ins"][code]
        kind = "made-up example" if i.get("synthetic") is True else (i.get("method") or "research")
        return f"\"{_md(i.get('finding', ''))}\" ({kind}, {code})"
    if code in lk["asm"]:
        return f"Our guess, not tested yet: \"{_md(lk['asm'][code].get('statement', ''))}\" ({code})"
    return code


def render_screen(lk: dict, fm: dict) -> str:
    name, route = _screen_name(lk, fm)
    out = [RENDER_MARK, "", f"# {name}" + (f" (`{route}`)" if route else ""), ""]
    if fm.get("origin") == "inferred":
        out += ["> **Drafted from the built screen. Not confirmed yet.** Read it, fix anything wrong in "
                "[brief.md](brief.md), then change `origin: inferred` to `origin: authored` there.", ""]
    roles = [_role(lk, fm.get("primary_role"))]
    purpose = PURPOSE_WORDS.get(str(fm.get("experience_purpose")), str(fm.get("experience_purpose", "")))
    out += [f"**For:** {roles[0]}. **Used for:** {purpose}. **How often:** {fm.get('frequency', '?')}. "
            f"**On:** {fm.get('device', '?')}. **Cost of a mistake:** {fm.get('cost_of_mistake', '?')}.", ""]
    jobs = fm.get("jobs") or []
    if jobs:
        out += ["## Why someone comes here", ""] + [f"- {_job_sentence(lk, j)}" for j in jobs] + [""]
    tasks = [t for t in fm.get("tasks") or [] if isinstance(t, dict)]
    if tasks:
        out += ["## What they do here", "", "| Task | Most steps it should take |", "|---|---|"]
        out += [f"| {_md(t.get('goal', ''))} | {_md(t.get('step_target', ''))} |" for t in tasks] + [""]
    panels = [p for p in fm.get("panels") or [] if isinstance(p, dict)]
    elems = fm.get("required_elements") or []
    if panels or elems:
        out += ["## What's on it", ""]
        out += [f"- **{_md(p.get('name', ''))}** helps answer: {_md(p.get('decision', ''))}" for p in panels]
        goals = {str(x.get("id")): str(x.get("goal", "")) for x in tasks if isinstance(x, dict)}
        must = [f"{_md(v)} ({k})" + "".join(f", for \"{_md(goals.get(d, d))}\"" for d in _ids(e.get("drives")))
                for e in elems if isinstance(e, dict) for k, v in e.items() if k != "drives"]
        if must:
            out += [f"- Must have: {', '.join(must)}"]
        data = [d for d in fm.get("data") or [] if isinstance(d, dict)]
        for d in data:
            o = lk["objects"].get(str(d.get("object")), {})
            out += [f"- {o.get('label') or _humanize(str(d.get('object', '')))} (how many): {_md(d.get('volume', ''))}"]
        out += [""]
    states = fm.get("states") or {}
    if isinstance(states, dict) and states:
        out += ["## When it isn't the usual view", "", "| Situation | What the person sees |", "|---|---|"]
        out += [f"| {label} | {_md(states[k])} |" for k, label in STATE_WORDS if k in states]
        failures = [f for f in fm.get("failures") or [] if isinstance(f, dict)]
        out += [f"| If {_md(f.get('failure', ''))} | {_md(f.get('recovery', ''))} |" for f in failures] + [""]
    own = {fm.get("nav"), fm.get("id")}
    entry = [e for e in fm.get("entry") or [] if e not in own]
    exit_ = [e for e in fm.get("exit") or [] if e not in own]
    if fm.get("entry") or exit_:
        out += ["## Where it sits", "", f"- Reached from: {', '.join(_place(lk, e) for e in entry) or 'it opens first'}",
                f"- Leads to: {', '.join(_place(lk, e) for e in exit_) or 'nothing listed'}", ""]
    measure = str(fm.get("success_measure") or "Not set").rstrip(".")
    out += ["## How we'll know it works", "", f"{measure}.", ""]
    oos = fm.get("out_of_scope") or []
    if oos:
        out += ["## Not part of this screen", ""] + [f"- {_md(x)}" for x in oos] + [""]
    decs = [d for d in fm.get("decisions") or [] if isinstance(d, dict)]
    if decs:
        out += ["## Why it's built this way", ""]
        for d in decs:
            cites = d.get("cites") or []
            cites = cites if isinstance(cites, list) else [cites]
            out += [f"- **{_md(d.get('decision', ''))}.** Because: " + "; ".join(_source(lk, c) for c in cites)]
        out += [""]
    return "\n".join(out).rstrip() + "\n"


def render_overview(lk: dict) -> str:
    rows = []
    for sid, s in lk["screens"].items():
        fm = s["fm"]
        name, route = _screen_name(lk, fm)
        job = lk["jobs"].get(str((fm.get("jobs") or [""])[0]), {})
        why = re.sub(r"^I want (to )?", "", str(job.get("motivation") or "").strip().rstrip(".")) or "?"
        state = "Draft, needs your OK" if fm.get("origin") == "inferred" else "Confirmed"
        rows.append(f"| [{name}]({s['dir']}/README.md) | `{route}` | {_role(lk, fm.get('primary_role'))} | {_md(why)} | {state} |")
    drafts = sum(1 for s in lk["screens"].values() if s["fm"].get("origin") == "inferred")
    return "\n".join([
        RENDER_MARK, "", "# Screens", "",
        "Each screen has a brief: a one-page job description. It says who the screen is for, what they come to do, "
        "what it shows when things go wrong, and why it's built the way it is. Click a screen to read its brief in words.", "",
        f"{len(rows)} screens. {drafts} are drafts written from the built app, waiting for a person to confirm them." if drafts
        else f"{len(rows)} screens, all confirmed.", "",
        "| Screen | Address | For | They want to | Brief |", "|---|---|---|---|---|", *rows, "",
        "Each folder's `brief.md` holds the same facts in the form the checks read. Change that file, "
        "then run `python3 09-tools/design-harness.py render <project> --write` from the workspace.", ""])


def render_intent(lk: dict, intent: dict) -> str:
    """The intent in plain words, with the jobs that serve each outcome, for the person who confirms it."""
    out = ["<!-- Generated by design-harness.py render from intent.yaml. Edit intent.yaml, not this file. -->", "",
           "# What this project is for", ""]
    if intent.get("origin") != "authored":
        out += ["> **Drafted by an agent. Not confirmed yet.** Read it, fix anything wrong in [intent.yaml](intent.yaml), "
                "then run `design-harness.py confirm <project>`. Until then the harness can only warn.", ""]
    elif str(intent.get("confirmed_concept") or "") != concept_print(intent.get("concept")):
        out += ["> **The concept changed since this was confirmed.** Re-read the page, then confirm it again.", ""]
    concept = intent.get("concept") if isinstance(intent.get("concept"), dict) else {}
    if concept:
        out += ["## What it is", "", f"**{_md(concept.get('is', '')).rstrip('.')}.**" + (f" Kind: {_md(concept['kind'])}." if concept.get("kind") else ""), ""]
        nots = [x for x in concept.get("is_not") or [] if isinstance(x, dict)]
        if nots:
            out += ["## What it isn't", ""]
            for x in nots:
                out.append(f"- **{_md(x.get('statement', '')).rstrip('.')}.**" + (f" Instead: {_md(x['instead'])}." if x.get("instead") else ""))
            out.append("")
        out += ["Everything below follows from this. If the concept changes, re-read the rest of the page.", ""]
    out += ["The harness checks the project against this page: every job should serve an outcome or a principle, "
            "and nothing should work toward a non-goal or toward something the project isn't.", ""]
    serving: dict[str, list[str]] = {}
    for jid, j in lk["jobs"].items():
        for x in (j.get("serves") or []):
            serving.setdefault(str(x), []).append(jid)
    titles = {"outcomes": "Outcomes", "principles": "Principles", "non_goals": "Not doing", "constraints": "Limits"}
    for part in INTENT_PARTS:
        items = [x for x in intent.get(part) or [] if isinstance(x, dict)]
        if not items:
            continue
        out += [f"## {titles[part]}", ""]
        for x in items:
            line = f"- **{_md(x.get('statement', ''))}**"
            extra = []
            if x.get("for"):
                extra.append("for " + ", ".join(_role(lk, r).split(",")[0] for r in x["for"]))
            if x.get("measure"):
                extra.append(f"measured by: {_md(x['measure'])}" + (f", by {x['by']}" if x.get("by") else ""))
            if extra:
                line += " (" + "; ".join(extra) + ")"
            out.append(line)
            if part in ("outcomes", "principles"):
                jobs = serving.get(str(x.get("id")), [])
                out.append(f"    - Served by: {'; '.join(_job_sentence(lk, j) for j in jobs)}" if jobs
                           else "    - No job serves this yet.")
        out.append("")
    aud = [a for a in intent.get("audience") or [] if isinstance(a, dict)]
    if aud:
        out += ["## Who it's for, in order", ""]
        for a in sorted(aud, key=lambda a: a.get("order") or 99):
            mark = " The owner is one of them, so the owner's own word counts as evidence about them." if a.get("owner_is_one") else \
                " The owner's own word is not evidence about them: claims need research with them."
            out.append(f"1. {_role(lk, a.get('role'))}.{mark}")
        out.append("")
    loose = [jid for jid, j in lk["jobs"].items() if not j.get("serves")]
    if loose:
        out += ["## Jobs that serve nothing here", "", *[f"- {_job_sentence(lk, j)}" for j in loose], ""]
    return "\n".join(out)


def _as_date(v: Any) -> _dt.date | None:
    if isinstance(v, _dt.date):
        return v
    try:
        return _dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def analyse_competition(project: Path, design: Path, policy: dict) -> dict:
    """Score each job from a feature map: the project today, the best free rival, the best paid rival.
    competition.yaml names the map (feature_map), the rivals (RIV-xx with the map's `surface` key) and,
    per job, the map's feature ids. A cell's value turns into 0-3 by defaults.competition.scale."""
    cfg = policy["defaults"]["competition"]
    data = _read_yaml(design / "competition.yaml") or {}
    data = data if isinstance(data, dict) else {}
    rivals = {str(r["id"]): r for r in data.get("rivals") or [] if isinstance(r, dict) and r.get("id")}
    errors, unknown = [], []
    fmap, feats = {}, {}
    if data.get("feature_map"):
        fp = project / str(data["feature_map"])
        if fp.is_file():
            fmap = json.loads(fp.read_text(encoding="utf-8"))
            feats = {f["id"]: f for f in fmap.get("features") or [] if isinstance(f, dict) and f.get("id")}
        else:
            errors.append(f"feature_map {data['feature_map']} not found")
    surfaces = {s.get("id") for s in fmap.get("surfaces") or [] if isinstance(s, dict)}
    for rid, r in rivals.items():
        if r.get("surface") and fmap and r["surface"] not in surfaces and not isinstance(r.get("cells"), dict):
            unknown.append(f"{rid} names surface {r['surface']}, not in the feature map")

    # ours_now: {feature id: built | built-unwired | planned | absent} corrects the map's own column
    # where the project has moved on since the map was made; each entry should say where it was seen.
    now = {str(k): (v.get("v") if isinstance(v, dict) else v) for k, v in (data.get("ours_now") or {}).items()}

    # a rival the map doesn't cover carries its own cells: {feature id: full | partial | flag | absent | unknown}
    own = {str(r.get("surface") or rid): {str(k): v for k, v in (r.get("cells") or {}).items()}
           for rid, r in rivals.items() if isinstance(r.get("cells"), dict)}

    def cell(f: dict, key: str | None, ours: bool = False) -> float | None:
        if ours and f.get("id") in now:
            return cfg["ours_scale"].get(now[f["id"]])
        if not ours and key in own and f.get("id") in own[key]:
            v = own[key][f["id"]]
            return cfg["scale"].get(v.get("v") if isinstance(v, dict) else v)
        c = (f.get("warpcore_today") if ours else (f.get("cells") or {}).get(key)) or {}
        v = c.get("v") if isinstance(c, dict) else c
        return (cfg["ours_scale"] if ours else cfg["scale"]).get(v)

    def avg(xs: list) -> float:
        xs = [x for x in xs if x is not None]
        return sum(xs) / len(xs) if xs else 0.0

    jdata = _read_yaml(design / "model" / "jobs.yaml") if (design / "model" / "jobs.yaml").is_file() else None
    all_jobs = [str(j["id"]) for j in ((jdata or {}).get("jobs") or []) if isinstance(j, dict) and j.get("id")]
    jobs = {}
    for row in data.get("jobs") or []:
        if not isinstance(row, dict) or not row.get("job"):
            continue
        ids = [x for x in row.get("features") or [] if isinstance(x, str)]
        unknown += [f"{row['job']} names feature {x}, not in the feature map" for x in ids if x not in feats]
        fs = [feats[x] for x in ids if x in feats]
        ours = avg([cell(f, None, True) for f in fs]) if row.get("ours") is None else float(row["ours"])
        best = {"free": ("none", 0.0), "paid": ("none", 0.0)}
        for rid, r in rivals.items():
            kind = "free" if r.get("pricing") in ("free", "open-source") else "paid"
            if r.get("status") in ("dead", "sunsetting"):
                continue        # a tool on its way out is no reason to stop
            vals = [cell(f, r.get("surface") or rid) for f in fs]
            if 2 * sum(v is not None for v in vals) < len(fs):
                continue        # the research is silent on most of this job's features for this tool
            sc = avg(vals)
            if sc > best[kind][1]:
                best[kind] = (rid, sc)
        target = float(row.get("target", 3))
        jobs[str(row["job"])] = {"n": len(fs), "ours": ours, "target": target, "gap": max(0.0, target - ours),
                                 "free": best["free"], "paid": best["paid"], "effort": row.get("effort"),
                                 "covered_free": len(fs) > 0 and best["free"][1] >= max(cfg["covered_at"], ours)}
    diffs = []
    for d in data.get("differentiators") or []:
        if not isinstance(d, dict):
            continue
        fs = [feats[x] for x in d.get("features") or [] if x in feats]
        hit = next((rid for rid, r in rivals.items() if r.get("pricing") in ("free", "open-source") and r.get("status") not in ("dead", "sunsetting")
                    and fs and all((cell(f, r.get("surface") or rid) or 0) >= cfg["scale"]["full"] for f in fs)), None)
        diffs.append({**d, "matched_by": hit})
    return {"data": data, "rivals": rivals, "jobs": jobs, "all_jobs": all_jobs, "errors": errors,
            "unknown": unknown, "differentiators": diffs}


def render_competition(lk: dict, comp: dict) -> str:
    """The competition record in words: per job, how the project compares with the best free and paid tool."""
    data, rivals, jobs = comp["data"], comp["rivals"], comp["jobs"]

    def link(x: dict) -> str:
        """A tool's home page (url), else its source when that is a web address."""
        for k in ("url", "source"):
            v = str(x.get(k) or "")
            if v.startswith(("https://", "http://", "../")):
                return v        # ../ is a file in the repo, relative to the design folder
        return ""

    def name(rid: str) -> str:
        r = rivals.get(rid) or {}
        label = _md(str(r.get("name") or rid))
        return f"[{label}]({link(r)})" if link(r) else label

    out = ["<!-- Generated by design-harness.py render from competition.yaml. Edit competition.yaml, not this file. -->", "",
           "# Who else does this, and is it worth continuing", "",
           f"Checked {data.get('checked', '?')}. Scores run 0 (missing) to 3 (shipped and solid), averaged over each job's features. "
           "A tool counts only where the research covers at least half of a job's features, and never while it is shutting down.", ""]
    v = data.get("verdict") if isinstance(data.get("verdict"), dict) else {}
    if v:
        who = "decided by a person" if str(v.get("decided_by") or "").startswith("SIG-") else "an agent's recommendation, not decided"
        out += [f"## Verdict: {_md(str(v.get('recommendation', '?')))} ({who})", "", _md(str(v.get("rationale", ""))), ""]
        if v.get("review_by"):
            out += [f"Review again by {v['review_by']}.", ""]
    out += ["## By job", "", "| Job | Ours | Best free | Best paid or freemium | Left to build |", "|---|---|---|---|---|"]
    for jid, s in jobs.items():
        job = lk["jobs"].get(jid) or {}
        label = re.sub(r"^I want (to )?", "", _md(str(job.get("motivation") or jid))).rstrip(".")
        flag = " (a free tool already does this)" if s["covered_free"] else ""
        out.append(f"| {label}{flag} | {s['ours']:.1f} | {name(s['free'][0])} {s['free'][1]:.1f} | "
                   f"{name(s['paid'][0])} {s['paid'][1]:.1f} | {s.get('effort') or '?'} |")
    out.append("")
    if comp["differentiators"]:
        out += ["## What only this project does", ""]
        for d in comp["differentiators"]:
            tail = f" **A free tool matches it: {name(d['matched_by'])}.**" if d.get("matched_by") else ""
            out.append(f"- {_md(str(d.get('statement', '')))}{tail}")
        out.append("")
    out += ["## The tools", "", "| Tool | Price | Reach | Status | Checked |", "|---|---|---|---|---|"]
    for rid, r in rivals.items():
        src = str(r.get("source") or "")
        price = f"{_md(str(r.get('pricing', '?')))}: {_md(str(r.get('price', '')))}"
        if src.startswith("http") and src != link(r):
            price += f" ([source]({src}))"
        reach = _md(str(r.get("reach") or "")) + (f", {_md(str(r['stars']))} stars" if r.get("stars") else "")
        out.append(f"| {name(rid)} | {price} | {reach} | {_md(str(r.get('status', '?')))} | {r.get('checked', '?')} |")
    out.append("")
    disc = data.get("discovery") if isinstance(data.get("discovery"), dict) else {}
    srcs = [x for x in disc.get("sources") or [] if isinstance(x, dict)]
    cons = [x for x in disc.get("considered") or [] if isinstance(x, dict)]
    if srcs:
        out += ["## How the field was searched", ""]
        out += [f"- {_md(str(x.get('kind', '')))}: " + (f"[{_md(str(x.get('name', '')))}]({link(x)})" if link(x) else _md(str(x.get("name", ""))))
                + f", {x.get('checked', '')}" for x in srcs] + [""]
    if cons:
        out += ["## Every tool screened", "", "| Tool | In or out | Why |", "|---|---|---|"]
        out += [f"| {'[' + _md(str(x.get('name'))) + '](' + link(x) + ')' if link(x) else _md(str(x.get('name')))} | "
                f"{_md(str(x.get('decision', '?')))} | {_md(str(x.get('reason', '')))} |" for x in cons] + [""]
    return "\n".join(out)


# ---------------------------------------------------------------- IA validity (Sean, 2026-12-10)
# Not "is there a sitemap?" but: what structures exist, do they point at each other, what has no place,
# what drives no action, and where could the architecture be tighter. Everything here reads the design
# records (and the wiring's built routes); the adversarial review adds a fresh reader's judgment.

PROSE_KEYS = ("text", "paragraph", "note", "copy", "description", "hint", "help", "body")
STATE_MAX_WORDS = 14        # state copy longer than this many words is prose, not a state


def _ids(v: Any) -> list[str]:
    v = v if isinstance(v, list) else ([v] if v else [])
    return [str(x) for x in v if isinstance(x, (str, int))]


def ia_fingerprint(design: Path) -> str:
    """What an IA review looked at: the model files, the flows, and each brief's tasks, elements and states."""
    parts = []
    for rel in ("model/sitemap.yaml", "model/vocabulary.yaml", "model/objects.yaml", "model/jobs.yaml"):
        f = design / rel
        parts.append(f.read_text(encoding="utf-8") if f.is_file() else "")
    parts += [f.read_text(encoding="utf-8") for f in sorted((design / "flows").glob("FLOW-*.y*ml"))]
    for d in sorted((design / "screens").glob("SCR-*")):
        fm = frontmatter((d / "brief.md").read_text(encoding="utf-8")) if (d / "brief.md").is_file() else None
        if fm:
            parts.append(json.dumps({k: fm.get(k) for k in ("id", "nav", "jobs", "tasks", "required_elements", "states", "entry", "exit")},
                                    sort_keys=True, default=str))
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:12]


def analyse_ia(design: Path, routes: list[str], intent_ids: dict | None = None) -> dict:
    lk = render_lookups(design)
    nav, jobs, objs, roles, scr = lk["nav"], lk["jobs"], lk["objects"], lk["roles"], lk["screens"]
    vdata = _read_yaml(design / "model" / "vocabulary.yaml") if (design / "model" / "vocabulary.yaml").is_file() else None
    terms = [t for t in ((vdata or {}).get("terms") or []) if isinstance(t, dict) and t.get("term")]
    flows = []
    for f in sorted((design / "flows").glob("FLOW-*.y*ml")):
        d = _read_yaml(f)
        if isinstance(d, dict):
            flows.append(d)
    briefs = {sid: s["fm"] for sid, s in scr.items()}
    tasks = {str(t.get("id")): sid for sid, fm in briefs.items() for t in fm.get("tasks") or [] if isinstance(t, dict)}

    def place(x: str) -> str:
        """An entry or exit may name a place (NAV-) or a screen (SCR-); both mean the screen's place."""
        return x if x in nav else str((briefs.get(x) or {}).get("nav") or x)
    elements = [(sid, e) for sid, fm in briefs.items() for e in fm.get("required_elements") or [] if isinstance(e, dict)]
    inv = {"built routes": len(routes), "nav places": len(nav), "screens": len(briefs), "jobs": len(jobs),
           "objects": len(objs), "roles": len(roles), "terms": len(terms), "flows": len(flows),
           "flow steps": sum(len(f.get("steps") or []) for f in flows), "tasks": len(tasks), "screen elements": len(elements)}
    # IA-12: every cross-reference resolves
    broken = []
    for nid, n in nav.items():
        if n.get("parent") and str(n["parent"]) not in nav:
            broken.append(f"{nid} parent {n['parent']}")
        broken += [f"{nid} serves {j}" for j in _ids(n.get("serves")) if j not in jobs]
    for sid, fm in briefs.items():
        if fm.get("nav") and str(fm["nav"]) not in nav:
            broken.append(f"{sid} nav {fm['nav']}")
        broken += [f"{sid} job {j}" for j in _ids(fm.get("jobs")) if j not in jobs]
        broken += [f"{sid} shows {d.get('object')}" for d in fm.get("data") or [] if isinstance(d, dict) and d.get("object") not in objs]
        broken += [f"{sid} {k} {x}" for k in ("entry", "exit") for x in _ids(fm.get(k)) if place(x) not in nav]
    for fl in flows:
        if fl.get("job") not in jobs:
            broken.append(f"{fl.get('id')} job {fl.get('job')}")
        broken += [f"{fl.get('id')} step {s.get('id')} screen {s.get('screen')}" for s in fl.get("steps") or []
                   if isinstance(s, dict) and s.get("screen") not in briefs]
    for rid, r in roles.items():
        broken += [f"{rid} can act on {o}" for o in (r.get("can") or {}) if o not in objs]
    # IA-13: coverage gaps
    gaps = []
    served_by_nav = {j for n in nav.values() for j in _ids(n.get("serves"))}
    on_screens = {j for fm in briefs.values() for j in _ids(fm.get("jobs"))}
    in_flows = {str(f.get("job")) for f in flows}
    for jid in jobs:
        miss = [w for w, ok in (("no place in the sitemap", jid in served_by_nav), ("no screen", jid in on_screens),
                                ("no flow", jid in in_flows)) if not ok]
        if miss:
            gaps.append(f"{jid}: {', '.join(miss)}")
    shown = {str(d.get("object")) for fm in briefs.values() for d in fm.get("data") or [] if isinstance(d, dict)}
    for oid, o in objs.items():
        if oid not in shown:
            who = [rid for rid, r in roles.items() if oid in (r.get("can") or {})]
            gaps.append(f"{oid} ({o.get('label', '')}) has no screen that shows it" + (f", yet {', '.join(who)} can act on it" if who else ""))
    gaps += [f"{sid} has no place in the sitemap" for sid, fm in briefs.items() if not fm.get("nav")]
    # reachability: top-level places, their children, and every exit a screen offers
    reach = {nid for nid, n in nav.items() if not n.get("parent")}
    changed = True
    while changed:
        changed = False
        for nid, n in nav.items():
            if nid not in reach and str(n.get("parent")) in reach:
                reach.add(nid); changed = True
        for sid, fm in briefs.items():
            if str(fm.get("nav")) in reach:
                for x in map(place, _ids(fm.get("exit"))):
                    if x in nav and x not in reach:
                        reach.add(x); changed = True
    gaps += [f"{nid} can't be reached from the top level or any screen's exits" for nid in nav if nid not in reach]
    # IA-14: dead weight, things that drive no job or action
    dead = []
    for nid, n in nav.items():
        js = _ids(n.get("serves"))
        if not js:
            dead.append(f"{nid} serves no job")
        elif intent_ids is not None and jobs and all(not jobs.get(j, {}).get("serves") for j in js):
            dead.append(f"{nid} serves only jobs that serve nothing in the intent")
    dead += [f"{sid} has no jobs or no tasks" for sid, fm in briefs.items() if not fm.get("jobs") or not fm.get("tasks")]
    linked = {o for oid, o_ in objs.items() for o in re.findall(r"OBJ-[a-z0-9-]+", " ".join(map(str, o_.get("relationships") or []))) if o != oid}
    for oid in objs:
        if oid not in shown and oid not in linked and not any(oid in (r.get("can") or {}) for r in roles.values()):
            dead.append(f"{oid} is used nowhere: no screen, role or other object names it")
    words = " ".join(str(x) for x in [*(n.get("label") for n in nav.values()), *(o.get("label") for o in objs.values()),
                                      *(json.dumps(fm.get("required_elements"), default=str) for fm in briefs.values()),
                                      *(t.get("goal") for fm in briefs.values() for t in fm.get("tasks") or [] if isinstance(t, dict)),
                                      *(json.dumps(fm.get("states"), default=str) for fm in briefs.values())]).lower()
    dead += [f"term \"{t['term']}\" appears in no label, element, task or state" for t in terms
             if str(t["term"]).split(" (")[0].lower() not in words]
    prose = [f"{sid}: {k}" for sid, e in elements for k in e if k in PROSE_KEYS]
    drives = [(sid, e) for sid, e in elements if e.get("drives")]
    bad_drives = [f"{sid} element drives {d}" for sid, e in drives for d in _ids(e.get("drives")) if d not in tasks]
    long_states = [f"{sid} {k} ({len(str(v).split())} words)" for sid, fm in briefs.items()
                   for k, v in (fm.get("states") or {}).items() if k != "no_permission" and len(str(v).split()) > STATE_MAX_WORDS]
    # IA-15: where the architecture could be tighter (proposals, not faults)
    tighten = []
    for nid, n in nav.items():
        par = nav.get(str(n.get("parent") or ""))
        route, proute = str(n.get("route") or ""), str((par or {}).get("route") or "")
        if par and proute not in ("", "/") and not route.startswith(proute.rstrip("/") + "/"):
            tighten.append(f"{nid} sits under {par.get('label', n.get('parent'))} in the sitemap but its address {route} doesn't")
        depth, cur = 0, n
        while cur and cur.get("parent") and depth < 9:
            depth, cur = depth + 1, nav.get(str(cur["parent"]))
        if depth > 3:
            tighten.append(f"{nid} is {depth + 1} levels deep")
    kids: dict[str, list[str]] = {}
    for nid, n in nav.items():
        kids.setdefault(str(n.get("parent") or "top"), []).append(nid)
    for par, ks in kids.items():
        if par != "top" and len(ks) == 1 and par in nav and ":" not in str(nav[ks[0]].get("route") or ""):
            # a list with its item page (a :param child) is a normal pair, not a branch to fold
            tighten.append(f"{nav[par].get('label', par)} has one child, {ks[0]}: fold it in, or say why it stands alone")
        same: dict[str, list[str]] = {}
        for k in ks:
            same.setdefault(",".join(sorted(_ids(nav[k].get("serves")))), []).append(k)
        tighten += [f"siblings serve the same job ({j}): {', '.join(v)}; merge or split the job" for j, v in same.items() if j and len(v) > 1]
    labels: dict[str, list[str]] = {}
    for nid, n in nav.items():
        labels.setdefault(str(n.get("label", "")).lower(), []).append(nid)
    tighten += [f"label \"{l}\" used by {', '.join(v)}" for l, v in labels.items() if l and len(v) > 1]
    banned = {b.lower(): t["term"] for t in terms for b in t.get("banned") or []}
    tighten += [f"{nid} label \"{n.get('label')}\" is a banned word for \"{banned[str(n.get('label', '')).lower()]}\""
                for nid, n in nav.items() if str(n.get("label", "")).lower() in banned]
    # IA-16: flows walk the structure: each step must be reachable from the one before
    flow_links = []
    for fl in flows:
        steps = [s for s in fl.get("steps") or [] if isinstance(s, dict)]
        for a, b in zip(steps, steps[1:]):
            fa, fb = briefs.get(str(a.get("screen"))) or {}, briefs.get(str(b.get("screen"))) or {}
            na, nb = str(fa.get("nav") or ""), str(fb.get("nav") or "")
            ok = (a.get("screen") == b.get("screen") or nb in map(place, _ids(fa.get("exit"))) or not (nav.get(nb) or {}).get("parent")
                  or str((nav.get(nb) or {}).get("parent")) == na or str((nav.get(na) or {}).get("parent")) == nb)
            if not ok:
                flow_links.append(f"{fl.get('id')}: {a.get('id')} {a.get('screen')} -> {b.get('id')} {b.get('screen')} has no path "
                                  f"(add {nb} to {a.get('screen')}'s exits, or change the flow)")
        if steps and fl.get("job") not in _ids((briefs.get(str(steps[-1].get("screen"))) or {}).get("jobs")):
            flow_links.append(f"{fl.get('id')} ends on {steps[-1].get('screen')}, which doesn't serve {fl.get('job')}")
    return {"lk": lk, "flows": flows, "inventory": inv, "broken": broken, "gaps": gaps, "dead": dead, "prose": prose,
            "drives": len(drives), "elements": len(elements), "bad_drives": bad_drives, "long_states": long_states,
            "tighten": tighten, "flow_links": flow_links, "jobs_without_flow": [j for j in jobs if j not in in_flows]}


def _mermaid_id(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def render_flows(ia: dict) -> str:
    """Every flow as a diagram, with the screens it crosses; a step with no path from the one before is dashed."""
    lk = ia["lk"]
    out = ["<!-- Generated by design-harness.py render from flows/*.yaml and the screen briefs. Edit those, not this file. -->", "",
           "# Flows", "", "Each flow is one job, step by step. A dashed arrow is a step the app gives no path to; "
           "a red box is a failure the step can hit.", ""]
    bad = " ".join(ia["flow_links"])
    for fl in ia["flows"]:
        fid, job = str(fl.get("id")), lk["jobs"].get(str(fl.get("job")), {})
        out += [f"## {fid}: {_md(str(job.get('motivation') or fl.get('job')))}", "", "```mermaid", "flowchart LR"]
        steps = [s for s in fl.get("steps") or [] if isinstance(s, dict)]
        for s in steps:
            scr = lk["screens"].get(str(s.get("screen")), {}).get("fm") or {}
            name = _screen_name(lk, scr)[0] if scr else str(s.get("screen"))
            sid = _mermaid_id(str(s.get("id")))
            out.append(f'  {sid}["{name}<br/>{str(s.get("action", "")).replace(chr(34), "")}"]')
            if s.get("failure"):
                out.append(f'  {sid}_f(["{str(s["failure"]).replace(chr(34), "")}"]):::fail')
                out.append(f"  {sid} -.-> {sid}_f")
        for a, b in zip(steps, steps[1:]):
            arrow = "-.->" if f"{a.get('id')} " in bad and f"-> {b.get('id')} " in bad else "-->"
            out.append(f"  {_mermaid_id(str(a.get('id')))} {arrow} {_mermaid_id(str(b.get('id')))}")
        out += ["  classDef fail fill:#fde8e8,stroke:#c0392b", "```", ""]
    if ia["jobs_without_flow"]:
        out += ["## Jobs with no flow", "", *[f"- {_job_sentence(lk, j)}" for j in ia["jobs_without_flow"]], ""]
    return "\n".join(out)


def render_ia(ia: dict) -> str:
    """The IA in one page: what structures exist, and what the harness found wrong or loose in them."""
    out = ["<!-- Generated by design-harness.py render. Edit the model, flows and briefs, not this file. -->", "",
           "# Information architecture: what's there and what's loose", "",
           "| Structure | Count |", "|---|---|", *[f"| {k} | {v} |" for k, v in ia["inventory"].items()], ""]
    sections = [("References that point at nothing", ia["broken"]), ("Gaps: no place, no screen, no flow, no way in", ia["gaps"]),
                ("Dead weight: drives no job or action", ia["dead"] + ia["bad_drives"]),
                ("Prose where a state or action should be", [f"element {p}" for p in ia["prose"]] + [f"state {s}" for s in ia["long_states"]]),
                ("Where it could be tighter (proposals)", ia["tighten"]), ("Flow steps with no path", ia["flow_links"])]
    for title, items in sections:
        out += [f"## {title}", ""] + ([f"- {_md(x)}" for x in items] if items else ["Nothing found."]) + [""]
    out += [f"{ia['drives']} of {ia['elements']} screen elements say which task they drive (`drives:` in the brief).", ""]
    return "\n".join(out)


def render_files(project: Path, design_dir: str) -> dict[Path, str]:
    design = project / design_dir
    lk = render_lookups(design)
    files = {design / "screens" / s["dir"] / "README.md": render_screen(lk, s["fm"]) for s in lk["screens"].values()}
    if lk["screens"]:
        files[design / "screens" / "README.md"] = render_overview(lk)
    intent = _read_yaml(design / "intent.yaml") if (design / "intent.yaml").is_file() else None
    if isinstance(intent, dict):
        files[design / "intent.md"] = render_intent(lk, intent)
    if (design / "model" / "sitemap.yaml").is_file():
        wiring_routes = []
        wf = project / ".design-harness.json"
        if wf.is_file():
            wiring_routes = list((json.loads(wf.read_text(encoding="utf-8")) or {}).get("routes") or [])
        ia = analyse_ia(design, wiring_routes)
        files[design / "ia.md"] = render_ia(ia)
        if ia["flows"]:
            files[design / "flows" / "README.md"] = render_flows(ia)
    if (design / "competition.yaml").is_file():
        files[design / "competition.md"] = render_competition(lk, analyse_competition(project, design, load_policy()))
    return files


# ---------------------------------------------------------------- project runners (phase 2, step 1)
# A project's own scripts already do some phase-2 checks (lint, contrast, axe). `.design-harness.json`
# maps each script to the check IDs it covers: {"runs": {"lint:tokens": {"checks": ["VD-01"], "covers": "...",
# "partial": true}}}. `partial` means the script checks only part of what the check asks, so it warns, never passes.
# `subject` (default "project") puts the result on one screen, such as a screen's task walkthroughs, or on
# each screen of a list, when one script walks several screens.
# `skip_exit` names an exit code that means "did not run here" (a platform skip): reported as skip, never pass.
# That map is a person's claim, reviewed in the project's PR. `run` executes the scripts and keeps the
# last result per script in <results>/runs.json; `evaluate` reports those checks from it, tied to the commit.

RUNS_FILE = "runs.json"


def runs_map(wiring: dict) -> dict[str, dict]:
    out = {}
    for script, spec in (wiring.get("runs") or {}).items():
        spec = {"checks": spec} if isinstance(spec, list) else dict(spec or {})
        spec["checks"] = [c for c in spec.get("checks") or [] if isinstance(c, str)]
        out[script] = spec
    return out


def runs_errors(policy: dict, wiring: dict) -> list[str]:
    checks = {c["id"]: c for c in policy["checks"]}
    errs = []
    for script, spec in runs_map(wiring).items():
        if not spec["checks"]:
            errs.append(f"runs.{script}: names no checks")
        subj = spec.get("subject")
        if subj is not None and not (isinstance(subj, str) or (isinstance(subj, list) and subj and all(isinstance(x, str) for x in subj))):
            errs.append(f"runs.{script}: subject must be a screen ID or a list of them")
        if spec.get("skip_exit") is not None and (not isinstance(spec["skip_exit"], int) or spec["skip_exit"] == 0):
            errs.append(f"runs.{script}: skip_exit must be a non-zero exit code")
        for cid in spec["checks"]:
            if cid not in checks:
                errs.append(f"runs.{script}: unknown check {cid}")
            elif checks[cid]["runner"] != "phase-2":
                errs.append(f"runs.{script}: {cid} is the evaluator's own check, not a runner's")
    return errs


def package_runner(project: Path) -> list[str]:
    if (project / "pnpm-lock.yaml").is_file():
        return ["pnpm", "run"]
    if (project / "yarn.lock").is_file():
        return ["yarn", "run"]
    return ["npm", "run"]


def run_script(project: Path, script: str, timeout: int) -> dict:
    """Run one package script at the project root; keep its exit code and the end of its output."""
    started = _dt.datetime.now(_dt.timezone.utc)
    cmd = package_runner(project) + [script]
    try:
        r = subprocess.run(cmd, cwd=project, capture_output=True, text=True, timeout=timeout, check=False)
        code, out = r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired as exc:
        code, out = 124, f"timed out after {timeout}s\n" + str(exc.stdout or "")[-2000:]
    except OSError as exc:
        code, out = 127, str(exc)
    tail = "\n".join(re.sub(r"\x1b\[[0-9;]*m", "", out).strip().splitlines()[-15:])
    return {"script": script, "command": " ".join(cmd), "exit": code,
            "seconds": round((_dt.datetime.now(_dt.timezone.utc) - started).total_seconds(), 1),
            "commit": _git(project, "rev-parse", "HEAD"), "dirty": bool(_git(project, "status", "--porcelain")),
            "at": started.strftime("%Y-%m-%dT%H:%M:%SZ"), "tail": tail}


def load_runs(results: Path) -> dict[str, dict]:
    p = results / RUNS_FILE
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    except ValueError:
        return {}


MEASURED_DIR = "measured"


def load_measured(results: Path) -> dict:
    """What the project's own browser and code measured (routes, crawl, flows), each stamped with its commit.

    Files the project writes under <results_dir>/measured/:
      routes.json  {"commit", "measured_at", "routes": ["/", "/c/:chat", ...]}       every route the code answers
      crawl.json   {"commit", "measured_at", "start": "/", "pages": [{"route", "url", "depth", "way_back",
                    "names": ["heading Home", "button New chat", ...], "text": "..."}]}  clicked from the start page
      flows/*.json {"commit", "measured_at", "flow": "FLOW-01", "kind": "walk" | "failure", "step": "STEP-..",
                    "status": "passed" | "failed", "steps": 3, "target": 4, "error": "..."}  one per flow test
    """
    d = results / MEASURED_DIR
    out: dict = {"flows": []}
    for name in ("routes", "crawl"):
        f = d / f"{name}.json"
        try:
            out[name] = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
        except ValueError:
            out[name] = None
    for f in sorted((d / "flows").glob("*.json")) if (d / "flows").is_dir() else []:
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(rec, dict) and rec.get("flow"):
            out["flows"].append(rec)
    return out


def route_shape(route: Any) -> str:
    """/projects/:project/settings and /projects/:id/settings are the same address: compare shapes, not names."""
    r = str(route or "").split("?")[0].rstrip("/") or "/"
    return re.sub(r":[A-Za-z0-9_]+", ":", r)


def element_label(e: dict) -> tuple[str, str, str | None]:
    """(kind, as written, what to look for on screen). A label is written as it shows, with a capital letter
    ("Needs you"); a description in lower case ("the box at the foot") can't be looked for, so it needs `find:`."""
    find = e.get("find")
    kind, text = next(((str(k), str(v)) for k, v in e.items() if k not in ("find", "drives")), ("?", ""))
    if find:
        return kind, text, str(find)
    first = text.split(",")[0].strip()
    return kind, text, first if first[:1].isupper() else None


# ---------------------------------------------------------------- evaluator

class Eval:
    def __init__(self, project: Path, policy: dict, wiring: dict):
        self.project, self.policy, self.w = project, policy, wiring
        self.design = project / wiring["design_dir"]
        self.results_dir = project / wiring["results_dir"]
        self.checks = {c["id"]: c for c in policy["checks"]}
        self.ids = policy["id_patterns"]
        self.results: list[dict] = []
        self.insights: dict[str, dict] = {}
        self.assumptions: dict[str, dict] = {}
        self.briefs: dict[str, dict] = {}
        self.flows: list[dict] = []
        self.intent: dict = {}
        self.intent_ids: dict[str, str] = {}  # INT id -> the part it sits in (outcomes, principles, ...)
        self.owner_roles: set[str] = set()

    def r(self, check: str, subject: str, status: str, evidence: str) -> None:
        c = self.checks[check]
        if c.get("pilot") and status == "fail":
            # A validity check in its pilot warns where it would fail, until Sean says which ones block.
            status, evidence = "warn", evidence + " (pilot check: warns, never blocks)"
        self.results.append({"check": check, "gate": c["gate"], "harness": c["harness"], "tag": c["tag"],
                             "subject": subject, "status": status, "evidence": evidence})

    def missing(self, check: str, subject: str, evidence: str) -> None:
        """A harness-format artifact is absent: warn and adopt when the project has its own form of it, else fail."""
        eq = equivalents(self.project, self.policy, check, self.w["results_dir"], self.w.get("ignore") or ())
        if not eq:
            self.r(check, subject, "fail", evidence)
            return
        shown = ", ".join(eq[:4]) + (f" and {len(eq) - 4} more" if len(eq) > 4 else "")
        self.r(check, subject, "warn", f"{evidence}; the project has its own: {shown}. Adopt it, do not start over")
        self.results[-1]["adopt"] = eq

    def _match(self, kind: str, value: Any) -> bool:
        return isinstance(value, str) and re.match(self.ids[kind], value) is not None

    # -- C0
    def c0(self) -> None:
        found = context_sources(self.project, self.policy)
        n = len(found["repo_docs"]) + len(found["agent_context"])
        self.r("C0-SOURCES", "project", "pass" if n else "warn",
               f"{len(found['repo_docs'])} repo docs, {len(found['agent_context'])} agent-context files, "
               f"{len(found['workspace'])} workspace notes" + ("" if n else "; nothing to learn the project from"))
        digest = self.results_dir / "context.md"
        if not digest.is_file():
            self.r("C0-DIGEST", "project", "fail", "no .design-harness/context.md; run `context --write`, then fill it")
            return
        secs = _sections(digest.read_text(encoding="utf-8"))
        empty = [s for s in CONTEXT_SECTIONS if _empty(secs.get(s))]
        unsourced = []
        for s in CONTEXT_SECTIONS:
            for line in (secs.get(s) or "").splitlines():
                t = line.strip().lstrip("-* ").strip()
                if t and t.lower() != "none found" and not re.search(r"\[[^\]]+\]\s*\.?$", t):
                    unsourced.append(f"{s}: {t[:60]}")
        if empty or unsourced:
            self.r("C0-DIGEST", "project", "fail",
                   "; ".join(filter(None, [f"empty: {', '.join(empty)}" if empty else "",
                                           f"{len(unsourced)} claims without a [source]" if unsourced else ""])))
        else:
            self.r("C0-DIGEST", "project", "pass", "every section filled, every claim sourced")

    # -- PI: what the project is for (validity checks, Sean 2026-12-10)
    def intent_gate(self) -> None:
        path = self.design / "intent.yaml"
        if not path.is_file():
            self.r("INT-01", "project", "fail", f"no {self.w['design_dir']}/intent.yaml: nothing says what the project "
                   "is for, so nothing can be checked against it. Draft one (origin: inferred) for a person to confirm")
            return
        data = _read_yaml(path)
        self.intent = data if isinstance(data, dict) else {}
        req = self.policy["artifacts"]["intent"]["required"]
        empty = [k for k in req if _empty(self.intent.get(k))]
        bad_ids = []
        for part in INTENT_PARTS:
            for item in self.intent.get(part) or []:
                iid = (item or {}).get("id") if isinstance(item, dict) else None
                if not self._match("intent", iid) or iid in self.intent_ids:
                    bad_ids.append(str(iid))
                else:
                    self.intent_ids[iid] = part
        concept = self.intent.get("concept") if isinstance(self.intent.get("concept"), dict) else {}
        is_not = [x for x in concept.get("is_not") or [] if isinstance(x, dict)]
        for item in is_not:
            iid = item.get("id")
            if not self._match("intent", iid) or iid in self.intent_ids:
                bad_ids.append(str(iid))
            else:
                self.intent_ids[iid] = "is_not"
        thin = [k for k in ("is", "kind") if _empty(concept.get(k))] + ([] if is_not else ["is_not"])
        if "concept" not in empty and thin:
            empty.append("concept " + "/".join(thin))
        for a in self.intent.get("audience") or []:
            if isinstance(a, dict) and a.get("owner_is_one") is True and a.get("role"):
                self.owner_roles.add(str(a["role"]))
        n = {part: len(self.intent.get(part) or []) for part in INTENT_PARTS}
        said = (f"a concept with {len(is_not)} things it isn't; {n['outcomes']} outcomes, {n['principles']} principles, "
                f"{n['non_goals']} non-goals, {n['constraints']} constraints")
        seen, now = str(self.intent.get("confirmed_concept") or ""), concept_print(concept)
        if empty or bad_ids:
            self.r("INT-01", "project", "fail", "; ".join(filter(None, [
                f"empty: {', '.join(empty)}" if empty else "",
                f"missing, malformed or repeated ids: {', '.join(bad_ids[:5])}" if bad_ids else ""])))
        elif self.intent.get("origin") != "authored":
            self.r("INT-01", "project", "warn", f"{said}, drafted by an agent: a person must confirm it (`design-harness.py confirm`)")
        elif not seen:
            self.r("INT-01", "project", "warn", f"{said}, confirmed, but not against this concept: run "
                   f"`design-harness.py confirm` after reading the outcomes, principles and non-goals beside it")
        elif seen != now:
            self.r("INT-01", "project", "warn", f"the concept changed since the intent was confirmed ({seen} -> {now}): "
                   "re-read every outcome, principle, non-goal and limit against it, then confirm again")
        else:
            self.r("INT-01", "project", "pass", f"{said}, confirmed against this concept")

    def trace(self) -> None:
        """INT-02: every job serves an outcome or principle; screens and flows name known jobs."""
        if not self.intent_ids:
            self.r("INT-02", "project", "skip", "no usable intent record to trace to (INT-01)")
            return
        jdata = _read_yaml(self.design / "model" / "jobs.yaml") if (self.design / "model" / "jobs.yaml").is_file() else None
        jobs = {str(j["id"]): j for j in ((jdata or {}).get("jobs") or []) if isinstance(j, dict) and j.get("id")}
        loose, wrong, against = [], [], []
        for jid, j in jobs.items():
            serves = j.get("serves") or []
            serves = serves if isinstance(serves, list) else [serves]
            if not serves:
                loose.append(jid)
            for x in serves:
                part = self.intent_ids.get(str(x))
                if part is None:
                    wrong.append(f"{jid}->{x}")
                elif part in ("non_goals", "is_not"):
                    against.append(f"{jid}->{x}")
                elif part not in ("outcomes", "principles"):
                    wrong.append(f"{jid}->{x} (a {part[:-1].replace('_', '-')}, not an outcome or principle)")
        unknown = sorted({f"{sid}:{j}" for sid, b in self.briefs.items() if b.get("fm")
                          for j in (b["fm"].get("jobs") or []) if j not in jobs}
                         | {f"{fl.get('id', '?')}:{fl.get('job')}" for fl in self.flows if fl.get("job") not in jobs})
        served = {str(x) for j in jobs.values() for x in (j.get("serves") or []) if isinstance(x, str)}
        idle = [i for i, part in self.intent_ids.items() if part == "outcomes" and i not in served]
        problems = list(filter(None, [
            f"jobs that serve nothing in the intent: {', '.join(loose)}" if loose else "",
            f"jobs that serve a non-goal or something the project isn't: {', '.join(against)}" if against else "",
            f"unknown or wrong targets: {', '.join(wrong[:5])}" if wrong else "",
            f"screens or flows naming unknown jobs: {', '.join(unknown[:5])}" if unknown else ""]))
        note = f"; outcomes no job serves: {', '.join(idle)}" if idle else ""
        if problems:
            self.r("INT-02", "project", "fail", "; ".join(problems) + note)
        else:
            self.r("INT-02", "project", "warn" if idle else "pass",
                   f"all {len(jobs)} jobs serve an outcome or principle" + note)

    def strength(self, iid: str) -> int:
        """An insight's evidence level, E0 to E4. Missing reads as E1, the owner's word."""
        m = re.match(r"^E([0-4])$", str((self.insights.get(iid) or {}).get("strength") or "E1"))
        return int(m.group(1)) if m else 1

    def asm_state(self, aid: str) -> str:
        st = str((self.assumptions.get(aid) or {}).get("status") or "open").strip().lower()
        return "confirmed" if st in ("confirmed", "supported") else st

    def asm_backed(self, a: dict) -> bool:
        if self._match("signoff", a.get("confirmed_by")):
            return True
        res = a.get("test_result") if isinstance(a.get("test_result"), dict) else {}
        return bool(self.policy["defaults"].get("confirm_by_test")) and res.get("pass_rule_met") is True and not _empty(res.get("evidence"))

    def ia_validity(self) -> None:
        """IA-12 to IA-17: what structures exist, whether they hold together, and where they are loose."""
        if not (self.design / "model" / "sitemap.yaml").is_file():
            self.r("IA-12", "project", "skip", "no sitemap yet (IA-02)")
            return
        ia = analyse_ia(self.design, list(self.w.get("routes") or []), self.intent_ids or None)
        inv = ", ".join(f"{v} {k}" for k, v in ia["inventory"].items())
        self.r("IA-12", "project", "fail" if ia["broken"] else "pass",
               (f"{len(ia['broken'])} references point at nothing: {'; '.join(ia['broken'][:5])}; " if ia["broken"] else "") + inv)
        self.r("IA-13", "project", "fail" if ia["gaps"] else "pass",
               f"{len(ia['gaps'])} gaps: {'; '.join(ia['gaps'][:6])}" if ia["gaps"] else "every job has a place, a screen and a flow; every object a screen; every place a way in")
        dead = ia["dead"] + ia["bad_drives"] + [f"prose element {p}" for p in ia["prose"]] + [f"long state {s}" for s in ia["long_states"]]
        self.r("IA-14", "project", "fail" if dead else "pass",
               (f"{len(dead)} items drive no job or action: {'; '.join(dead[:6])}; " if dead else "nothing found that drives no job; ")
               + f"{ia['drives']} of {ia['elements']} screen elements name the task they drive")
        self.r("IA-15", "project", "warn" if ia["tighten"] else "pass",
               f"{len(ia['tighten'])} proposals: {'; '.join(ia['tighten'][:6])}" if ia["tighten"] else "no merges, folds or label clashes found")
        fl = ia["flow_links"] + [f"{j} has no flow" for j in ia["jobs_without_flow"]]
        self.r("IA-16", "project", "fail" if fl else "pass",
               f"{len(fl)} breaks: {'; '.join(fl[:5])}" if fl else f"all {len(ia['flows'])} flows walk paths the app offers")
        # IA-17: a fresh reader tried to break the IA, on this version of it
        fp = ia_fingerprint(self.design)
        reviews = []
        for f in sorted((self.design / "reviews").glob("IA-*.y*ml")):
            d = _read_yaml(f)
            if isinstance(d, dict):
                reviews.append((f.name, d))
        if not reviews:
            self.r("IA-17", "project", "fail", "no adversarial IA review: run `design-harness.py critic <project> --lens ia --write` "
                   "and give the bundle to a fresh session that has not seen the design work")
        else:
            name, last = reviews[-1]
            open_high = [str(x.get("id")) for x in last.get("findings") or [] if isinstance(x, dict)
                         and x.get("severity") == "high" and x.get("status", "open") == "open"]
            stale = str(last.get("bundle")) != fp
            self.r("IA-17", "project", "fail" if stale or open_high else "pass",
                   "; ".join(filter(None, [f"{name}: {len(last.get('findings') or [])} findings",
                                           f"the IA changed since ({last.get('bundle')} -> {fp}): review again" if stale else "",
                                           f"open high-severity: {', '.join(open_high)}" if open_high else ""])))

    def competition(self) -> None:
        """UR-18 to UR-20: who else does this, how well, and is continuing worth the effort (Sean, 2026-12-10)."""
        path = self.design / "competition.yaml"
        if not path.is_file():
            self.r("UR-18", "project", "fail", f"no {self.w['design_dir']}/competition.yaml: nothing compares the project "
                   "with free and paid tools that do the same jobs")
            return
        comp = analyse_competition(self.project, self.design, self.policy)
        data, rivals = comp["data"], comp["rivals"]
        # UR-18: the field is mapped, both free and paid, and fresh
        holes = [f"{rid} lacks {', '.join(k for k in ('pricing', 'status', 'checked', 'source') if _empty(r.get(k)))}"
                 for rid, r in rivals.items() if any(_empty(r.get(k)) for k in ("pricing", "status", "checked", "source"))]
        free = [rid for rid, r in rivals.items() if r.get("pricing") in ("free", "open-source")]
        paid = [rid for rid, r in rivals.items() if r.get("pricing") in ("paid", "freemium")]
        max_age = int(self.policy["defaults"].get("competition_max_age_days", 120))
        dates = [d for d in (_as_date(data.get("checked")), *(_as_date(r.get("checked")) for r in rivals.values())) if d]
        stale = [f"checked {min(dates).isoformat()}, over {max_age} days ago"] if dates and (TODAY - min(dates)).days > max_age else []
        cfgc = self.policy["defaults"]["competition"]
        disc = data.get("discovery") if isinstance(data.get("discovery"), dict) else {}
        srcs = [x for x in disc.get("sources") or [] if isinstance(x, dict)]
        kinds = {str(x.get("kind")) for x in srcs if x.get("kind")}
        cons = [x for x in disc.get("considered") or [] if isinstance(x, dict)]
        undecided = [str(x.get("name")) for x in cons if x.get("decision") not in ("in", "out") or _empty(x.get("reason"))]
        niche = [rid for rid, r in rivals.items() if r.get("reach") == "niche"]
        narrow = []
        if len(kinds) < cfgc["min_source_kinds"] or "directory" not in kinds:
            narrow.append(f"searched {len(srcs)} sources of {len(kinds)} kinds ({', '.join(sorted(kinds)) or 'none'}); "
                          f"needs {cfgc['min_source_kinds']} kinds, one a directory or awesome list")
        if len(cons) < cfgc["min_considered"]:
            narrow.append(f"{len(cons)} candidates screened; needs {cfgc['min_considered']}, each in or out with a reason")
        if undecided:
            narrow.append(f"screened with no decision or reason: {', '.join(undecided[:4])}")
        if len(niche) < cfgc["min_niche"]:
            narrow.append(f"{len(niche)} niche rivals (reach: niche); needs {cfgc['min_niche']}: look past the popular tools")
        bad = [m for m in comp["errors"]] + holes + stale + narrow + \
              (["no free or open-source rival"] if not free else []) + (["no paid rival"] if not paid else [])
        said = (f"{len(rivals)} rivals ({len(free)} free or open-source, {len(paid)} paid, {len(niche)} niche); "
                f"{len(cons)} candidates screened from {len(srcs)} sources")
        self.r("UR-18", "project", "fail" if bad else "pass", f"{said}; " + "; ".join(bad[:6]) if bad else said)
        # UR-19: every job scored against the best free and best paid rival
        jobs = comp["jobs"]
        unscored = [j for j in comp["all_jobs"] if j not in jobs or jobs[j]["n"] == 0]
        covered = [j for j, s in jobs.items() if s["covered_free"]]
        lines = [f"{j}: ours {s['ours']:.1f}, free {s['free'][1]:.1f} ({s['free'][0]}), paid {s['paid'][1]:.1f} ({s['paid'][0]})"
                 for j, s in jobs.items() if s["n"]]
        problems = ([f"no scored features: {', '.join(unscored)}"] if unscored else []) + comp["unknown"][:4]
        cov = f"{len(covered)} of {len(jobs)} jobs a free rival already does at least as well: {', '.join(covered)}" if covered else \
              "no job is already done as well by a free rival"
        self.r("UR-19", "project", "fail" if problems else "pass", "; ".join(problems + [cov] + lines[:3]))
        # UR-20: effort, differentiators, and a person's verdict
        sizes = self.policy["defaults"]["competition"]["effort_weeks"]
        no_size = [j for j, s in jobs.items() if s["gap"] > 0 and s.get("effort") not in sizes]
        weeks = sum(sizes.get(s.get("effort"), 0) for s in jobs.values() if s["gap"] > 0)
        on_covered = sum(sizes.get(jobs[j].get("effort"), 0) for j in covered if jobs[j]["gap"] > 0)
        matched = [f"{d['id']} matched free by {d['matched_by']}" for d in comp["differentiators"] if d.get("matched_by")]
        v = data.get("verdict") if isinstance(data.get("verdict"), dict) else {}
        review = _as_date(v.get("review_by"))
        vproblems = []
        if v.get("recommendation") not in ("continue", "narrow", "adopt", "stop"):
            vproblems.append("no recommendation (continue, narrow, adopt or stop)")
        if _empty(v.get("rationale")):
            vproblems.append("no rationale")
        if not review or review < TODAY:
            vproblems.append("review date missing or past")
        if not self._match("signoff", v.get("decided_by")):
            vproblems.append("not decided by a person (decided_by: SIG-xxxx)")
        parts = [f"about {weeks} weeks left across jobs with a gap, {on_covered} of them on jobs a free rival already covers"]
        parts += [f"jobs with a gap and no effort size: {', '.join(no_size)}"] if no_size else []
        parts += [f"{len(comp['differentiators'])} differentiators"] + (["; ".join(matched)] if matched else [])
        parts += [f"verdict {v.get('recommendation') or '?'}: " + ", ".join(vproblems)] if vproblems else [f"verdict {v['recommendation']}, decided"]
        self.r("UR-20", "project", "fail" if no_size or matched or vproblems else "pass", "; ".join(parts))

    def validity_p0(self) -> None:
        """UR-13 to UR-16: does the research hold up, not just exist."""
        real = {i: fm for i, fm in self.insights.items() if fm.get("synthetic") is not True}
        if real:
            nolevel = [i for i, fm in real.items() if _empty(fm.get("strength"))]
            strong = [i for i in real if self.strength(i) >= 2]
            by_seg: dict[str, list[str]] = {}
            for i, fm in real.items():
                by_seg.setdefault(str(fm.get("segment") or "?"), []).append(i)
            thin = sorted(seg for seg, ids in by_seg.items() if seg not in self.owner_roles
                          and all(self.strength(i) <= 1 for i in ids))
            parts = [f"{len(strong)} of {len(real)} insights are stronger than the owner's own word (E2+)"]
            if thin:
                parts.append(f"described only by the owner's word: {', '.join(thin)}, so claims about them are assumptions")
            if nolevel:
                parts.append(f"{len(nolevel)} insights have no `strength` and read as E1")
            self.r("UR-13", "project", "fail" if not strong or thin else "pass", "; ".join(parts))
        else:
            self.r("UR-13", "project", "skip", "no real (non-synthetic) insights yet (UR-02)")
        opened = {a: x for a, x in self.assumptions.items() if self.asm_state(a) == "open"}
        late = []
        for aid, a in opened.items():
            try:
                due = a["test_by"] if isinstance(a.get("test_by"), _dt.date) else _dt.date.fromisoformat(str(a.get("test_by")))
            except (KeyError, ValueError):
                continue
            if due < TODAY:
                late.append(f"{aid} (due {due.isoformat()})")
        if self.assumptions:
            nxt = sorted(str(a.get("test_by")) for a in opened.values() if a.get("test_by"))
            self.r("UR-14", "project", "fail" if late else "pass",
                   f"past their test date and still open: {', '.join(late)}" if late else
                   f"{len(opened)} open assumptions, none overdue" + (f"; next test due {nxt[0]}" if nxt else ""))
            unplanned = [a for a, x in opened.items() if any(_empty(x.get(k)) for k in ("test_method", "pass_rule", "sample", "test_by", "owner"))]
            self.r("UR-15", "project", "fail" if unplanned else "pass",
                   f"open assumptions whose test can't run as written (needs method, sample, pass_rule, date, owner): {', '.join(unplanned)}"
                   if unplanned else f"all {len(opened)} open assumptions have a runnable test")
            unbacked = [f"{a} confirmed without a SIG" + (" or a passing test" if self.policy["defaults"].get("confirm_by_test") else "")
                        for a, x in self.assumptions.items() if self.asm_state(a) == "confirmed" and not self.asm_backed(x)]
            unbacked += [f"{a} refuted with no test_result" for a, x in self.assumptions.items()
                         if self.asm_state(a) == "refuted" and _empty(x.get("test_result"))]
            unbacked += [f"{a} has unknown status {x.get('status')!r}" for a, x in self.assumptions.items()
                         if self.asm_state(a) not in ("open", "confirmed", "refuted")]
            done = sum(1 for a in self.assumptions if self.asm_state(a) in ("confirmed", "refuted"))
            self.r("UR-16", "project", "fail" if unbacked else "pass",
                   "; ".join(unbacked) if unbacked else f"{done} of {len(self.assumptions)} assumptions settled, each with its record")

    def weak_cite(self, cite: str, role: str) -> str | None:
        """Why a citation can't carry a decision for `role`, or None when it can."""
        if cite in self.assumptions:
            st = self.asm_state(cite)
            if st == "confirmed" and self.asm_backed(self.assumptions[cite]):
                return None
            return f"{cite} is {'refuted' if st == 'refuted' else 'an untested guess'}"
        if cite in self.insights:
            fm, lvl = self.insights[cite], self.strength(cite)
            if fm.get("synthetic") is True:
                return f"{cite} is synthetic"
            if lvl >= 2:
                return None
            if lvl == 1 and str(fm.get("segment")) in self.owner_roles and role in self.owner_roles:
                return None
            if lvl == 0:
                return f"{cite} is E0, with no evidence"
            seg = str(fm.get("segment"))
            if seg not in self.owner_roles:
                return f"{cite} is E1, the owner's word about {seg}, a group the owner doesn't speak for"
            return f"{cite} is E1, the owner's word, applied to {role}"
        return f"{cite} is unknown"

    # -- P0
    def p0(self) -> None:
        req = self.policy["artifacts"]["insight"]["required"]
        files = sorted((self.design / "insights").glob("INS-*.md"))
        if not files:
            self.missing("UR-02", "project", f"no insights in {self.w['design_dir']}/insights/")
        bad = []
        for f in files:
            fm = frontmatter(f.read_text(encoding="utf-8")) or {}
            iid = fm.get("id") or f.stem
            self.insights[iid] = fm
            missing = [k for k in req if k not in fm or (k != "synthetic" and _empty(fm.get(k)))]
            if not self._match("insight", iid):
                missing.append("id pattern")
            if not isinstance(fm.get("synthetic"), bool):
                missing.append("synthetic true/false")
            if missing:
                bad.append(f"{iid} ({', '.join(missing)})")
        if files:
            self.r("UR-02", "project", "fail" if bad else "pass",
                   f"{len(files)} insights" + (f"; incomplete: {'; '.join(bad)}" if bad else ", all complete"))
        old = []
        max_age = self.policy["defaults"]["insight_max_age_days"]
        for iid, fm in self.insights.items():
            d = fm.get("date")
            try:
                day = d if isinstance(d, _dt.date) else _dt.date.fromisoformat(str(d))
                if (TODAY - day).days > max_age:
                    old.append(iid)
            except ValueError:
                pass
        if self.insights:
            self.r("UR-09", "project", "warn" if old else "pass",
                   f"older than {max_age} days: {', '.join(old)}" if old else "all within the age window")
        a = _read_yaml(self.design / "assumptions.yaml") if (self.design / "assumptions.yaml").is_file() else {}
        for item in (a or {}).get("assumptions", []) or []:
            if isinstance(item, dict) and item.get("id"):
                self.assumptions[str(item["id"])] = item
        self.validity_p0()
        self.competition()

    # -- P1
    def p1(self) -> None:
        local = [g for g in self.w["tokens"] if not g.startswith("pkg:")]
        tokens = [(t.relative_to(self.project).as_posix(), t.read_text(encoding="utf-8", errors="replace"))
                  for t in _walk(self.project, local, limit=200) if self.w["results_dir"] not in t.as_posix()]
        for g in self.w["tokens"]:
            if g.startswith("pkg:"):
                tokens += package_files(self.project, g, limit=200)
        drop = self.w.get("tokens_exclude") or []  # e.g. a Figma parity snapshot shipped beside the tokens
        tokens = [(label, text) for label, text in tokens
                  if not any(fnmatch.fnmatch(label.split(" (in ")[0], x) for x in drop)]
        if not tokens:
            self.missing("DS-0.1", "project", "no token files found by the wiring's `tokens` globs")
        else:
            non = [label for label, text in tokens if '"$value"' not in text]
            pkgs = sorted({g.split(":")[1] for g in self.w["tokens"] if g.startswith("pkg:")
                           and any(label.startswith(g.split(":")[1] + "/") for label, _ in tokens)})
            self.r("DS-0.1", "project", "fail" if non else "pass",
                   f"{len(tokens)} token files" + (f" (from {', '.join(pkgs)})" if pkgs else "")
                   + (f"; not DTCG ($value missing): {', '.join(non[:5])}" if non else
                      ", DTCG-shaped (tier and mode checks run in phase 2)"))
        contracts = _walk(self.project, self.w["contracts"], limit=400)
        upstream = self.w.get("upstream_ds") or []
        if contracts:
            self.r("DS-0.5", "project", "pass", f"{len(contracts)} component contracts (schema v0.2 validation runs in phase 2)")
        elif upstream:
            self.r("DS-0.5", "project", "skip", f"components come from {', '.join(upstream)}; their contracts are checked "
                   "in that system's own repo, and this project's gaps go there as GAP records")
        else:
            self.missing("DS-0.5", "project", "no component contracts found by the wiring's `contracts` globs")

    # -- P2
    def p2(self) -> None:
        m = self.design / "model"
        objs = _read_yaml(m / "objects.yaml") if (m / "objects.yaml").is_file() else None
        roles = _read_yaml(m / "roles.yaml") if (m / "roles.yaml").is_file() else None
        problems = []
        if not objs or not (objs.get("objects") if isinstance(objs, dict) else None):
            problems.append("no objects.yaml objects")
        else:
            for o in objs["objects"]:
                miss = [k for k in self.policy["artifacts"]["object-model"]["required"] if _empty((o or {}).get(k))]
                if miss:
                    problems.append(f"{(o or {}).get('id', '?')} missing {', '.join(miss)}")
        if not roles or not (roles.get("roles") if isinstance(roles, dict) else None):
            problems.append("no roles.yaml roles")
        if problems and all(x.startswith("no ") for x in problems):
            self.missing("IA-01", "project", "; ".join(problems))
        else:
            self.r("IA-01", "project", "fail" if problems else "pass", "; ".join(problems) or "object model and roles complete")
        site = _read_yaml(m / "sitemap.yaml") if (m / "sitemap.yaml").is_file() else None
        vocab = _read_yaml(m / "vocabulary.yaml") if (m / "vocabulary.yaml").is_file() else None
        problems = []
        self.nav = (site or {}).get("nav") or [] if isinstance(site, dict) else []
        if not self.nav:
            problems.append("no sitemap.yaml nav")
        for n in self.nav:
            src = (n or {}).get("label_source")
            if not (src in self.insights or src in self.assumptions):
                problems.append(f"{(n or {}).get('id', '?')} label_source {src!r} is not a known INS or ASM")
        if not vocab or not (vocab.get("terms") if isinstance(vocab, dict) else None):
            problems.append("no vocabulary.yaml terms")
        if problems and all(x.startswith("no ") for x in problems):
            self.missing("IA-02", "project", "; ".join(problems))
        else:
            self.r("IA-02", "project", "fail" if problems else "pass", "; ".join(problems[:6]) or "sitemap labels sourced, vocabulary present")

    # -- G0, G1, specified, baselines
    def screens(self) -> None:
        req = self.policy["artifacts"]["screen-brief"]["required"]
        for d in sorted((self.design / "screens").glob("SCR-*")):
            b = d / "brief.md"
            fm = frontmatter(b.read_text(encoding="utf-8")) if b.is_file() else None
            sid = (fm or {}).get("id") or d.name
            self.briefs[sid] = {"dir": d, "fm": fm}
            if not fm:
                self.r("UX-01", sid, "fail", "no brief.md, or it has no frontmatter")
                continue
            missing = [k for k in req if _empty(fm.get(k))]
            tasks = fm.get("tasks") or []
            if len(tasks) > 3:
                missing.append("more than three top tasks")
            for t in tasks:
                if not isinstance(t, dict) or any(_empty(t.get(k)) for k in ("id", "goal", "step_target")):
                    missing.append(f"task {t if not isinstance(t, dict) else t.get('id', '?')} needs id, goal, step_target")
            if missing:
                self.r("UX-01", sid, "fail", "empty or invalid: " + ", ".join(missing))
            elif fm.get("origin") == "inferred":
                self.r("UX-01", sid, "warn", "complete, but inferred from the built screen: a person must confirm it")
            else:
                self.r("UX-01", sid, "pass", "every field filled")
            bad, asm_used = [], set()
            for dec in fm.get("decisions") or []:
                cites = (dec or {}).get("cites") or []
                cites = cites if isinstance(cites, list) else [cites]
                ok = [c for c in cites if (c in self.insights and self.insights[c].get("synthetic") is not True)
                      or c in self.assumptions]
                asm_used |= {c for c in cites if c in self.assumptions}
                if not ok:
                    bad.append((dec or {}).get("decision", "?")[:50])
            self.r("UR-03", sid, "fail" if bad or not fm.get("decisions") else "pass",
                   (f"uncited: {'; '.join(bad)}" if bad else "every decision cites a real INS or an ASM")
                   if fm.get("decisions") else "no decisions listed")
            weak = [a for a in sorted(asm_used) if any(_empty(self.assumptions[a].get(k)) for k in ("owner", "test_method", "test_by"))]
            self.r("UR-04", sid, "warn" if weak else "pass",
                   f"assumptions without a test plan: {', '.join(weak)}" if weak else f"{len(asm_used)} assumptions, all with a test plan")
            role = str(fm.get("primary_role") or "")
            at_risk = []
            for dec in fm.get("decisions") or []:
                cites = (dec or {}).get("cites") or []
                cites = cites if isinstance(cites, list) else [cites]
                why = [self.weak_cite(str(c), role) for c in cites]
                if cites and all(why):
                    at_risk.append(f"\"{str((dec or {}).get('decision', '?'))[:40]}\" ({'; '.join(w for w in why if w)})")
            n_dec = len(fm.get("decisions") or [])
            self.r("UR-17", sid, "fail" if at_risk else "pass",
                   f"{len(at_risk)} of {n_dec} decisions rest only on weak ground: {' | '.join(at_risk[:3])}" if at_risk
                   else f"all {n_dec} decisions rest on evidence that fits {role or 'their role'}")
            states = fm.get("states") or {}
            need = ("loading", "empty", "error", "partial", "no_permission")
            miss = [s for s in need if s not in states]
            self.r("UI-09", sid, "fail" if miss else "pass", f"missing states: {', '.join(miss)}" if miss else "all five states listed")
            blank = [s for s in need if s in states and _empty(states.get(s))]
            self.r("CD-11", sid, "fail" if blank or miss else "pass",
                   f"no copy for: {', '.join(blank or miss)}" if blank or miss else "copy written for every state")
            fails = [f for f in fm.get("failures") or [] if not isinstance(f, dict) or _empty(f.get("recovery"))]
            self.r("UX-08", sid, "fail" if fails or not fm.get("failures") else "pass",
                   "a failure without recovery" if fails else ("failures listed with recovery" if fm.get("failures") else "no failures listed"))
            panels = [p for p in fm.get("panels") or [] if not isinstance(p, dict) or _empty(p.get("decision"))]
            self.r("UX-12", sid, "fail" if panels else "pass", f"{len(panels)} panels name no decision" if panels else "every panel names its decision")
        for f in sorted((self.design / "flows").glob("FLOW-*.y*ml")):
            data = _read_yaml(f)
            if isinstance(data, dict):
                self.flows.append(data)
        for sid, b in self.briefs.items():
            fm = b["fm"]
            if not fm:
                continue
            jobs = fm.get("jobs") or []
            lost = [j for j in jobs if not any(fl.get("job") == j and any((s or {}).get("screen") == sid for s in fl.get("steps") or [])
                                                for fl in self.flows)]
            self.r("UX-02", sid, "fail" if lost or not jobs else "pass",
                   f"jobs with no flow step on this screen: {', '.join(lost)}" if lost else
                   ("no jobs" if not jobs else "every job has a flow step here (element tracing runs in phase 2)"))
        known = set(self.briefs)
        for fl in self.flows:
            for s in fl.get("steps") or []:
                scr = (s or {}).get("screen")
                if scr and scr not in known:
                    self.briefs[scr] = {"dir": self.design / "screens" / scr, "fm": None, "orphan": "flow"}
                    self.r("UX-01", scr, "fail", f"named by {fl.get('id', '?')} {(s or {}).get('id', '')} but has no brief")
                    known.add(scr)
        covered = {(b.get("fm") or {}).get("nav") for b in self.briefs.values()}
        for n in getattr(self, "nav", None) or []:
            nid, route = (n or {}).get("id"), (n or {}).get("route")
            if nid and nid not in covered and route in (self.w.get("routes") or []):
                self.r("UX-01", nid, "fail", f"built route {route} has no screen brief; write one with `nav: {nid}` "
                       "and `origin: inferred` from the built screen, then have a person confirm it")
        routes = self.w.get("routes") or []
        if routes and getattr(self, "nav", None) is not None:
            site = {(n or {}).get("route") for n in self.nav}
            extra, missing = sorted(set(routes) - site), sorted(site - set(routes))
            self.r("IA-10", "project", "fail" if extra or missing else "pass",
                   f"built but not in sitemap: {extra[:5]}; in sitemap but not built: {missing[:5]}" if extra or missing
                   else "built routes match the sitemap")
        else:
            self.r("IA-10", "project", "skip", "no `routes` in the wiring; route crawling runs in phase 2")
        self._baselines()

    def _baselines(self) -> None:
        base = self.design / "baselines"
        pngs = sorted(p for p in base.rglob("*.png")) if base.is_dir() else []
        if not pngs:
            return
        lock = base / "baselines.lock.json"
        entries = json.loads(lock.read_text(encoding="utf-8")).get("baselines", {}) if lock.is_file() else {}
        sigs = {}
        sp = self.results_dir / "signoffs.jsonl"
        if sp.is_file():
            for line in sp.read_text(encoding="utf-8").splitlines():
                try:
                    s = json.loads(line)
                    sigs[s.get("id")] = s
                except ValueError:
                    pass
        open_ = [p.relative_to(base).as_posix() for p in pngs
                 if not (sigs.get((entries.get(p.relative_to(base).as_posix()) or {}).get("sig")) or {}).get("signer")]
        self.r("G7-BASELINES", "project", "human-only" if open_ else "pass",
               f"{len(open_)} of {len(pngs)} baselines have no SIG from a named person" if open_ else f"{len(pngs)} baselines signed")

    def ledger(self) -> dict:
        out = {}
        for sid, b in self.briefs.items():
            res = {x["check"]: x["status"] for x in self.results if x["subject"] == sid}
            state = "none"
            if b.get("fm") and res.get("UX-01") in ("pass", "warn"):
                state = "briefed"
                if res.get("UX-02") == "pass":
                    state = "flowed"
                    d, tasks = b["dir"], (b["fm"].get("tasks") or [])
                    walks = list((d / "walkthroughs").glob("*")) if (d / "walkthroughs").is_dir() else []
                    # A task may name its walkthrough where the project keeps browser tests (`walkthrough:` path).
                    walks += [t["walkthrough"] for t in tasks if isinstance(t, dict) and isinstance(t.get("walkthrough"), str)
                              and (self.project / t["walkthrough"]).is_file()]
                    fixtures = list((d / "fixtures").glob("*")) if (d / "fixtures").is_dir() else []
                    b["spec_missing"] = [n for n, ok in (("aria-template", (d / "aria.yaml").is_file()),
                                                        ("fixtures", bool(fixtures)),
                                                        ("walkthroughs", len(walks) >= len(tasks) and bool(walks))) if not ok]
                    if not b["spec_missing"]:
                        state = "specified"
            out[sid] = {"state": state, "entry_gate": self.entry_gate(sid)}
        return out

    def gate_status(self, subject: str) -> dict:
        order = [g["id"] for g in sorted(self.policy["gates"], key=lambda g: g["order"])]
        scope_project = {g["id"] for g in self.policy["gates"] if g["scope"] == "project"}
        out = {}
        for gid in order:
            subj = "project" if gid in scope_project else subject
            # A screen gate also counts whole-app results (a project script covers every screen).
            subjs = {subj} if gid in scope_project else {subj, "project"}
            sts = [x["status"] for x in self.results if x["gate"] == gid and x["subject"] in subjs]
            if "fail" in sts:
                out[gid] = "fail"
            elif "human-only" in sts:
                out[gid] = "human-only"
            elif "warn" in sts:
                out[gid] = "warn"
            elif sts and all(s in ("pass", "skip") for s in sts):
                ran = {x["check"] for x in self.results if x["gate"] == gid and x["subject"] in subjs}
                pending = [c for c in self.policy["checks"] if c["gate"] == gid and c["id"] not in ran]
                out[gid] = "pass" if not pending else "partial"
            else:
                out[gid] = "not-run"
        return out

    def entry_gate(self, subject: str) -> str:
        gs = self.gate_status(subject)
        for gid in ("C0", "PI", "P0", "P1", "P2", "G0", "G1"):
            if gs.get(gid) == "fail":
                return gid
        b = self.briefs.get(subject) or {}
        if b.get("spec_missing"):
            return "G3"
        for gid, st in gs.items():
            if gid in ("G8",):
                continue
            if st in ("fail", "not-run", "human-only"):
                return gid
        return "G8"

    def run(self) -> None:
        self.c0()
        self.intent_gate()
        self.p0()
        self.p1()
        self.p2()
        self.screens()
        self.ia_validity()
        self.measured()
        self.judged()
        self.trace()
        self.runs()
        self.corrections()
        self.ledger_cache = self.ledger()

    # -- step 3 of validity: what a fresh reader judged, and where each finding goes
    def judged(self) -> None:
        """UR-21 (G0): does each cited insight support its decision? UX-19 (G6): does each screen serve the intent?"""
        pairs = cite_pairs(self.design)
        cited = sorted({p["screen"] for p in pairs})
        last = _latest_review(self.design, "CITE")
        fp = cite_fingerprint(self.design)
        for sid in cited:
            if not last:
                self.r("UR-21", sid, "fail", "no citation review: run `design-harness.py critic <project> --lens cite --write` "
                       "and give the bundle to a fresh session that has not seen the design work")
                continue
            name, rev = last
            mine = [v for v in rev.get("verdicts") or [] if isinstance(v, dict) and str(v.get("screen")) == sid]
            n = sum(1 for p in pairs if p["screen"] == sid)
            bad = [f"{v.get('insight')} {v.get('verdict')}: {v.get('note', '')}".strip() for v in mine if v.get("verdict") in ("unrelated", "contradicts")]
            part = [f"{v.get('insight')}" for v in mine if v.get("verdict") == "partly"]
            stale = str(rev.get("bundle")) != fp
            status = "fail" if bad else ("warn" if part or stale or len(mine) < n else "pass")
            self.r("UR-21", sid, status, "; ".join(filter(None, [
                f"{name}: {n - len(bad) - len(part)} of {n} citations support their decision" if mine else f"{name} has no verdict for this screen",
                f"not a reason for the decision: {' | '.join(bad)}" if bad else "",
                f"supports only part of it: {', '.join(part)}" if part else "",
                f"the decisions or insights changed since ({rev.get('bundle')} -> {fp}): review again" if stale else ""])))
        last = _latest_review(self.design, "INTENT")
        crawl = load_measured(self.results_dir).get("crawl")
        fp = intent_fingerprint(self.design, crawl)
        briefed = sorted(s for s, b in self.briefs.items() if b.get("fm"))  # a screen a flow names with no brief is UX-01's finding
        if not self.intent:
            for sid in briefed:
                self.r("UX-19", sid, "skip", "no intent yet (INT-01)")
            return
        for sid in briefed:
            if not last:
                self.r("UX-19", sid, "fail", "no intent review: run `design-harness.py critic <project> --lens intent --write` "
                       "(after the measure script, so the screens as built are in it) and give it to a fresh session")
                continue
            name, rev = last
            v = next((x for x in rev.get("verdicts") or [] if isinstance(x, dict) and str(x.get("screen")) == sid), None)
            stale = str(rev.get("bundle")) != fp
            if not v:
                self.r("UX-19", sid, "warn", f"{name} has no verdict for this screen")
                continue
            verdict = str(v.get("verdict"))
            status = {"serves": "pass", "drifts": "warn", "conflicts": "fail"}.get(verdict, "warn")
            if stale and status == "pass":
                status = "warn"
            self.r("UX-19", sid, status, "; ".join(filter(None, [
                f"{name}: {verdict}" + (f" ({', '.join(_ids(v.get('against')))})" if v.get("against") else "") + (f": {v.get('note')}" if v.get("note") and verdict != "serves" else ""),
                f"the intent, the brief or the screen changed since ({rev.get('bundle')} -> {fp}): review again" if stale else ""])))

    def corrections(self) -> None:
        """INT-03: every open finding has a correction record, routed to the owner who can act on it."""
        recs = load_corrections(self.design)
        found = finding_keys(self.results, self.policy, self.design)
        if not found and not recs:
            self.r("INT-03", "project", "pass", "no findings to route")
            return
        have = {r.get("key") for r in recs if isinstance(r, dict)}
        unrouted = [k for k in found if k not in have]
        open_ = [r for r in recs if isinstance(r, dict) and r.get("status", "open") == "open"]
        gone = [r.get("id") for r in open_ if r.get("key") not in found]
        by = {}
        for r in open_:
            by[r.get("route")] = by.get(r.get("route"), 0) + 1
        self.r("INT-03", "project", "fail" if unrouted else ("warn" if gone else "pass"), "; ".join(filter(None, [
            f"{len(unrouted)} of {len(found)} findings have no correction record: run `design-harness.py correct <project> --write`" if unrouted else
            f"all {len(found)} findings routed",
            ("open: " + ", ".join(f"{n} {r}" for r, n in sorted(by.items()))) if by else "",
            f"{len(gone)} open records whose finding is gone (run `correct --write` to close them): {', '.join(map(str, gone[:5]))}" if gone else ""])))

    # -- step 2 of validity: the design against the built app, from what the project measured
    def _fresh(self, rec: dict | None, what: str) -> str:
        """'' when measured on this commit with a clean tree, else a note that says how old it is."""
        head = _git(self.project, "rev-parse", "HEAD")
        if not rec:
            return ""
        if rec.get("commit") != head or rec.get("dirty"):
            return f"; {what} measured on {str(rec.get('commit', ''))[:7] or '?'}, the code changed since: measure again"
        return ""

    def measured(self) -> None:
        """IA-18, IA-19, CD-13 (P2), UX-16 (G0) and UX-17, UX-18 (G1): does the built app match the design?"""
        m = load_measured(self.results_dir)
        how = "the project's measure script (see the harness README, Measured results)"
        nav = {str(n.get("id")): n for n in self.nav if isinstance(n, dict)}
        by_shape = {route_shape(n.get("route")): nid for nid, n in nav.items() if n.get("route")}
        # IA-18: the sitemap against the routes the code answers
        if not nav:
            self.r("IA-18", "project", "skip", "no sitemap yet (IA-02)")
        elif not m["routes"]:
            self.r("IA-18", "project", "fail", f"no measured routes: {how} writes {MEASURED_DIR}/routes.json")
        else:
            code = {route_shape(x) for x in m["routes"].get("routes") or []}
            wired = {route_shape(x) for x in self.w.get("routes") or []}
            probs = [f"the code answers {r} but the sitemap has no place for it" for r in sorted(code - set(by_shape))]
            probs += [f"{by_shape[r]} ({r}) is in the sitemap but the code doesn't answer it" for r in sorted(set(by_shape) - code)]
            if wired and wired != code:
                probs.append("the wiring's `routes` list differs from the code: " + ", ".join(sorted(wired ^ code)[:6]))
            self.r("IA-18", "project", "fail" if probs else "pass",
                   (f"{len(probs)} mismatches: {'; '.join(probs[:6])}" if probs else f"all {len(code)} routes the code answers are in the sitemap")
                   + self._fresh(m["routes"], "routes"))
        crawl = m["crawl"] or {}
        pages = {route_shape(pg.get("route")): pg for pg in crawl.get("pages") or [] if isinstance(pg, dict)}
        # IA-19: how many clicks from the start page, and a way back from each place
        limit = int((self.policy["defaults"].get("measured") or {}).get("reach_max_steps", 3))
        if not nav:
            self.r("IA-19", "project", "skip", "no sitemap yet (IA-02)")
        elif not m["crawl"]:
            self.r("IA-19", "project", "fail", f"no crawl: {how} writes {MEASURED_DIR}/crawl.json")
        else:
            probs, deepest = [], 0
            for shape, nid in sorted(by_shape.items(), key=lambda x: x[1]):
                pg, cap = pages.get(shape), int(nav[nid].get("max_steps") or limit)
                if not pg or pg.get("depth") is None:
                    probs.append(f"{nid} ({shape}) can't be reached by clicking from {crawl.get('start', '/')}")
                    continue
                deepest = max(deepest, int(pg["depth"]))
                if int(pg["depth"]) > cap:
                    probs.append(f"{nid} takes {pg['depth']} clicks (limit {cap})")
                if shape != route_shape(crawl.get("start", "/")) and not pg.get("way_back"):
                    probs.append(f"{nid} offers no way back to its parent or the start")
            self.r("IA-19", "project", "fail" if probs else "pass",
                   (f"{len(probs)} problems: {'; '.join(probs[:6])}" if probs
                    else f"every place within {limit} clicks (deepest {deepest}), each with a way back") + self._fresh(m["crawl"], "crawl"))
        # CD-13: the vocabulary as people see it on screen
        vf = self.design / "model" / "vocabulary.yaml"
        terms = [t for t in ((_read_yaml(vf) or {}).get("terms") or [] if vf.is_file() else []) if isinstance(t, dict) and t.get("term")]
        if not terms:
            self.r("CD-13", "project", "skip", "no vocabulary yet (IA-02)")
        elif not m["crawl"]:
            self.r("CD-13", "project", "fail", f"no crawl to read screen text from: {how} writes {MEASURED_DIR}/crawl.json")
        else:
            said: dict[str, set] = {}
            for shape, pg in pages.items():
                text = " ".join([str(pg.get("text") or ""), *map(str, pg.get("names") or [])]).lower()
                for t in terms:
                    for b in t.get("banned") or []:
                        if re.search(rf"(?<![\w-]){re.escape(str(b).lower())}(?![\w-])", text):
                            said.setdefault(f"\"{b}\" (say \"{t['term']}\")", set()).add(shape)
            alltext = " ".join(" ".join([str(pg.get("text") or ""), *map(str, pg.get("names") or [])]) for pg in pages.values()).lower()
            unseen = [str(t["term"]) for t in terms if str(t["term"]).split(" (")[0].lower() not in alltext]
            probs = [f"{w} on {', '.join(sorted(r)[:3])}" for w, r in sorted(said.items())]
            self.r("CD-13", "project", "fail" if probs else ("warn" if unseen else "pass"),
                   "; ".join(filter(None, [f"{len(probs)} banned words on screen: {'; '.join(probs[:6])}" if probs else "",
                                           f"{len(unseen)} terms never shown on a crawled screen: {', '.join(unseen[:8])}" if unseen else "",
                                           "" if probs or unseen else f"no banned word on {len(pages)} screens, every term shown"]))
                   + self._fresh(m["crawl"], "crawl"))
        # UX-16: each brief's required elements on its rendered screen
        for sid, b in sorted(self.briefs.items()):
            fm = b.get("fm") or {}
            els = [e for e in fm.get("required_elements") or [] if isinstance(e, dict)]
            if not fm or not els:
                continue
            route = (nav.get(str(fm.get("nav"))) or {}).get("route")
            pg = pages.get(route_shape(route)) if route else None
            if not m["crawl"]:
                self.r("UX-16", sid, "fail", f"no crawl: {how} writes {MEASURED_DIR}/crawl.json")
                continue
            if not pg:
                self.r("UX-16", sid, "fail", f"the crawl never rendered {route or 'its place'}: it can't be compared")
                continue
            seen = " | ".join([str(pg.get("text") or ""), *map(str, pg.get("names") or [])]).lower()
            missing, vague, found = [], [], 0
            for e in els:
                kind, text, look = element_label(e)
                if look is None:
                    vague.append(f"{kind} \"{text}\"")
                elif look.lower() in seen:
                    found += 1
                else:
                    missing.append(f"{kind} \"{look}\"")
            status = "fail" if missing else ("warn" if vague else "pass")
            self.r("UX-16", sid, status, "; ".join(filter(None, [
                f"{found} of {len(els)} required elements found on {pg.get('url', route)}",
                f"missing: {', '.join(missing)}" if missing else "",
                f"too vague to look for (write the label as it shows, or add `find:`): {', '.join(vague)}" if vague else ""]))
                + self._fresh(m["crawl"], "crawl"))
        # UX-17, UX-18: each flow run end to end, and each listed failure recovered
        runs: dict[tuple, dict] = {}
        for rec in m["flows"]:
            runs[(str(rec["flow"]), str(rec.get("kind", "walk")), str(rec.get("step") or ""))] = rec
        for fl in self.flows:
            fid = str(fl.get("id"))
            steps = [s for s in fl.get("steps") or [] if isinstance(s, dict)]
            rec = runs.get((fid, "walk", ""))
            if not rec:
                self.r("UX-17", fid, "fail", f"never run end to end: {how} writes {MEASURED_DIR}/flows/{fid}.json")
            else:
                target = fl.get("step_target") or rec.get("target")
                over = target is not None and rec.get("steps") is not None and int(rec["steps"]) > int(target)
                ok = rec.get("status") == "passed" and not over
                jumps = [str(j) for j in rec.get("jumps") or []]
                missed = [str(s.get("id")) for s in steps if rec.get("reached") is not None and str(s.get("id")) not in map(str, rec["reached"])]
                status = "fail" if not ok else ("warn" if jumps or missed else "pass")
                self.r("UX-17", fid, status,
                       f"{rec.get('status')}, {rec.get('steps', '?')} steps" + (f" of {target}" if target is not None else "")
                       + (f": {rec.get('error')}" if rec.get("error") and not ok else "")
                       + (f"; opened by address, not by clicking: {'; '.join(jumps[:3])}" if jumps else "")
                       + (f"; steps never reached: {', '.join(missed)}" if missed and ok else "") + self._fresh(rec, "flow"))
            fails = [s for s in steps if s.get("failure")]
            if not fails:
                continue
            probs, okn = [], 0
            for s in fails:
                fr = runs.get((fid, "failure", str(s.get("id"))))
                if not fr:
                    probs.append(f"{s.get('id')} \"{s.get('failure')}\" has no failure walkthrough")
                elif fr.get("status") != "passed":
                    probs.append(f"{s.get('id')} \"{s.get('failure')}\" did not recover" + (f": {fr.get('error')}" if fr.get("error") else ""))
                else:
                    okn += 1
            stale = next((self._fresh(runs.get((fid, "failure", str(s.get("id")))), "failure walk") for s in fails
                          if self._fresh(runs.get((fid, "failure", str(s.get("id")))), "x")), "")
            self.r("UX-18", fid, "fail" if probs else "pass",
                   (f"{okn} of {len(fails)} failures recover; " + "; ".join(probs) if probs else f"all {len(fails)} listed failures recover") + stale)

    # -- phase-2 checks the project's own scripts cover
    def runs(self) -> None:
        last = load_runs(self.results_dir)
        head = _git(self.project, "rev-parse", "HEAD")
        for script, spec in runs_map(self.w).items():
            rec = last.get(script)
            for cid in spec["checks"]:
                if cid not in self.checks or rec is None:
                    continue
                said = f"`{rec.get('command', script)}` exited {rec.get('exit')} on {str(rec.get('commit', ''))[:7] or '?'}"
                said += f" ({spec['covers']})" if spec.get("covers") else ""
                subjects = spec.get("subject") or "project"
                for subj in [subjects] if isinstance(subjects, str) else [str(x) for x in subjects]:
                    if spec.get("skip_exit") is not None and rec.get("exit") == spec["skip_exit"]:
                        self.r(cid, subj, "skip", said + "; the script did not run on that machine")
                    elif rec.get("exit") != 0:
                        self.r(cid, subj, "fail", said)
                    elif rec.get("commit") != head or rec.get("dirty"):
                        self.r(cid, subj, "warn", said + "; the code changed since: run again")
                    elif spec.get("partial"):
                        # The script checks only part of what the check asks: say so, never a full pass.
                        self.r(cid, subj, "warn", said + "; covers only part of this check")
                    else:
                        self.r(cid, subj, "pass", said)


# ---------------------------------------------------------------- requests, plan, readiness

def _trigger_for(policy: dict, check: str) -> dict | None:
    for t in policy["triggers"]:
        if t["check"] == check:
            return t
    return None


def derive_requests(ev: Eval) -> list[dict]:
    reqs, seen = [], set()
    for x in ev.results:
        if x["status"] not in ("fail", "warn"):
            continue
        t = _trigger_for(ev.policy, x["check"])
        if not t:
            continue
        if x.get("adopt"):
            eq = ev.policy["equivalents"][x["check"]]
            t = {**t, "call": eq["call"], "then": [], "need": eq["need"]}
        key = (t["call"], x["subject"], x["check"])
        if key in seen:
            continue
        seen.add(key)
        reqs.append({"from_check": x["check"], "to": t["call"], "then": t.get("then", []), "need": t["need"],
                     "subject": x["subject"], "blocking": t["blocks"] not in ("warn", "nothing"),
                     "resume": t["resume"], "why": x["evidence"], "sources": x.get("adopt", [])[:20]})
    for sid, b in ev.briefs.items():
        if b.get("spec_missing"):
            t = _trigger_for(ev.policy, "SPEC")
            reqs.append({"from_check": "SPEC", "to": t["call"], "then": [], "need": ", ".join(b["spec_missing"]),
                         "subject": sid, "blocking": True, "resume": t["resume"], "why": "write before build"})
    return reqs


def _rank(ev: Eval, sid: str) -> tuple:
    if sid.startswith("NAV-"):  # a built route with no brief: top-level places first, then the busiest hubs
        nav = getattr(ev, "nav", None) or []
        me = next((n for n in nav if (n or {}).get("id") == sid), {}) or {}
        kids = sum(1 for n in nav if (n or {}).get("parent") == sid)
        return (0 if me.get("parent") in (None, "null") else 1, -kids, 9, sid)
    fm = (ev.briefs.get(sid) or {}).get("fm") or {}
    cost = {"high": 0, "medium": 1, "low": 2}.get(str(fm.get("cost_of_mistake")), 3)
    freq = {"daily": 0, "weekly": 1, "monthly": 2}.get(str(fm.get("frequency")), 3)
    shared = -sum(1 for fl in ev.flows for s in fl.get("steps") or [] if (s or {}).get("screen") == sid)
    return (shared, cost, freq, sid)


def build_plan(ev: Eval, reqs: list[dict]) -> list[dict]:
    order = {g["id"]: g["order"] for g in ev.policy["gates"]}
    steps = []
    proj = [r for r in reqs if r["subject"] == "project"]
    for r in sorted(proj, key=lambda r: order.get(r["resume"], 99)):
        steps.append({"group": order.get(r["resume"], 99), **r})
    screens = sorted({r["subject"] for r in reqs if r["subject"] != "project"}, key=lambda s: _rank(ev, s))
    base = 10
    for i, sid in enumerate(screens):
        for r in sorted([r for r in reqs if r["subject"] == sid], key=lambda r: order.get(r["resume"], 99)):
            steps.append({"group": base + i, **r})
    for sid in sorted(ev.briefs, key=lambda s: _rank(ev, s)):
        if (ev.ledger_cache.get(sid) or {}).get("state") == "specified":
            steps.append({"group": 90, "from_check": "-", "to": "ops.gate", "then": [], "need": "G2 to G5 runners",
                          "subject": sid, "blocking": False, "resume": "G2", "why": "phase 2: rendering, lint, walkthroughs"})
    return steps


def readiness(ev: Eval, reqs: list[dict]) -> dict:
    out = {}
    for h in ev.policy["harnesses"]:
        mine = [r for r in reqs if r["to"].split(".")[0] == h]
        failing = sorted({x["check"] for x in ev.results if x["harness"] == h and x["status"] == "fail"})
        done = {x["check"] for x in ev.results}
        not_run = sum(1 for c in ev.policy["checks"] if c["harness"] == h and c["runner"] == "phase-2" and c["id"] not in done)
        out[h] = {"open_requests": len(mine), "failing_checks": failing,
                  "next": f"{mine[0]['to']} for {mine[0]['subject']}" if mine else "nothing waiting",
                  "phase_2_checks": not_run}
    return out


# ---------------------------------------------------------------- results I/O

def _jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def append_request(results: Path, req: dict, loop_guard: int) -> dict:
    path = results / "requests.jsonl"
    existing = _jsonl(path)
    key = (req["to"], req["subject"], req["from_check"])
    same = [e for e in existing if (e.get("to"), e.get("subject"), e.get("from_check")) == key]
    if any(e.get("status") == "open" for e in same):
        return next(e for e in same if e.get("status") == "open")
    n = 1 + max([int(str(e.get("id", "REQ-0"))[4:] or 0) for e in existing] or [0])
    rec = {"id": f"REQ-{n:04d}", **{k: req[k] for k in ("from_check", "to", "need", "subject", "blocking")},
           "then": req.get("then", []), "resume": req.get("resume"), "sources": req.get("sources", []), "status": "open",
           "escalate": len(same) + 1 >= loop_guard, "at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")}
    results.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    return rec


def write_results(ev: Eval, reqs: list[dict], commit: str) -> None:
    res = ev.results_dir
    at = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
    for x in ev.results:
        p = res / "results" / x["subject"] / f"{x['gate']}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        data = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
        data[x["check"]] = {**x, "tool": "design-harness.py phase 1", "commit": commit, "at": at}
        p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (res / "ledger.json").write_text(json.dumps(ev.ledger_cache, indent=2) + "\n", encoding="utf-8")
    for r in reqs:
        append_request(res, r, ev.policy["defaults"]["loop_guard"])


# ---------------------------------------------------------------- commands

def _prepare(args) -> tuple[Path, dict, dict, str, str]:
    policy = load_policy()
    project = resolve_project(args.project)
    wiring = load_wiring(project, policy)
    profile, cls = resolve_profile(project, policy, getattr(args, "profile", None))
    return project, policy, wiring, profile, cls


def _guard_write(project: Path, wiring: dict, cls: str) -> None:
    if cls == "local-only":
        _exclude_locally(project, wiring["results_dir"])


def cmd_check(_args) -> int:
    errs = check_policy(load_policy())
    for f in sorted(TEMPLATES.rglob("*")):
        if f.suffix in (".yaml", ".yml") and not isinstance(yaml_subset(f.read_text(encoding="utf-8")), dict):
            errs.append(f"template {f.relative_to(POLICY_DIR)} does not parse as a mapping")
    for e in errs:
        print(f"FAIL {e}")
    if not errs:
        p = load_policy()
        print(f"OK policy: {len(p['gates'])} gates, {len(p['checks'])} checks, {len(p['triggers'])} triggers, "
              f"mode {p['enforcement']['mode']} until {p['enforcement']['until']}")
    return 1 if errs else 0


def cmd_wire(args) -> int:
    project, policy, wiring, profile, cls = _prepare(args)
    target = project / (policy["defaults"]["wiring_file"] if cls == "commit" else f"{wiring['results_dir']}/wiring.json")
    body = {k: wiring[k] for k in ("design_dir", "results_dir", "tokens", "tokens_exclude", "ignore", "contracts", "stories", "routes",
                                 "app_url", "start", "figma", "upstream_ds")}
    print(f"profile {profile} ({cls}); wiring -> {target.relative_to(project)}")
    if not args.write:
        print(json.dumps(body, indent=2))
        print("dry run: add --write to create it")
        return 0
    _guard_write(project, wiring, cls)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        target.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    design = project / wiring["design_dir"]
    if cls == "commit" and not design.exists():
        shutil.copytree(TEMPLATES, design, ignore=shutil.ignore_patterns("context.md"))
        print(f"created {wiring['design_dir']}/ from the templates (replace the example content)")
    elif cls != "commit":
        print("employer or unknown profile: no design/ skeleton and no tool config written; "
              "generic tool config goes in by a feature branch and PR only")
    return 0


def cmd_context(args) -> int:
    project, policy, wiring, profile, cls = _prepare(args)
    found = context_sources(project, policy)
    n = {k: len(found[k]) for k in ("repo_docs", "agent_context", "design_sources", "workspace")}
    n["design_sources"] += len(found.get("links", []))
    print(f"context for {project.name} ({profile}): {n['repo_docs']} repo docs, {n['agent_context']} agent-context files, "
          f"{n['design_sources']} design sources, {n['workspace']} workspace notes")
    if args.write:
        _guard_write(project, wiring, cls)
        path = write_context(project, project / wiring["results_dir"], found)
        print(f"wrote {path.relative_to(project)}: fill each section, ending every claim with its [source]")
    else:
        print(render_sources(found))
    return 0


def _evaluate(args) -> tuple[Eval, list[dict], str, str]:
    project, policy, wiring, profile, cls = _prepare(args)
    ev = Eval(project, policy, wiring)
    ev.run()
    reqs = derive_requests(ev)
    return ev, reqs, profile, cls


def cmd_census(args) -> int:
    project, policy, wiring, profile, _cls = _prepare(args)
    found = context_sources(project, policy)
    design = project / wiring["design_dir"]
    counts = {
        "insights": len(list((design / "insights").glob("INS-*.md"))),
        "screens": len(list((design / "screens").glob("SCR-*"))),
        "flows": len(list((design / "flows").glob("FLOW-*"))),
        "token_files": len(_walk(project, [g for g in wiring["tokens"] if not g.startswith("pkg:")], 200))
        + sum(1 for g in wiring["tokens"] if g.startswith("pkg:") for label, _ in package_files(project, g, 200)
              if not any(fnmatch.fnmatch(label.split(" (in ")[0], x) for x in wiring.get("tokens_exclude") or [])),
        "contracts": len(_walk(project, wiring["contracts"], 400)),
        "stories": len(_walk(project, wiring["stories"], 400)),
        "routes_declared": len(wiring.get("routes") or []),
        "baselines": len(list((design / "baselines").rglob("*.png"))) if (design / "baselines").is_dir() else 0,
    }
    adoptable = {c: equivalents(project, policy, c, wiring["results_dir"], wiring.get("ignore") or ()) for c in policy.get("equivalents", {}) if not c.startswith("$")}
    out = {"project": project.name, "profile": profile, "context": {k: len(v) for k, v in found.items() if isinstance(v, list)},
           "artifacts": counts, "existing_work": {c: len(v) for c, v in adoptable.items()},
           "existing_runners": found.get("runners", {}), "visual": "rendering runs in phase 2"}
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"census {project.name} ({profile})")
        print("  context:   " + ", ".join(f"{k} {v}" for k, v in out["context"].items()))
        print("  artifacts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
        print("  existing:  " + ", ".join(f"{k} {v}" for k, v in out["existing_work"].items()) + "  (own-form work to adopt)")
        print("  runners:   " + ("; ".join(f"{g} {', '.join(v)}" for g, v in out["existing_runners"].items()) or "none"))
        print("  visual:    rendering runs in phase 2")
    return 0


def _exit(ev: Eval) -> int:
    if not blocking_now(ev.policy):
        return 0
    blocking = {"C0", "P0", "P1", "P2", "G0", "G1"}
    return 1 if any(x["status"] == "fail" and x["gate"] in blocking for x in ev.results) else 0


def cmd_evaluate(args) -> int:
    ev, reqs, profile, cls = _evaluate(args)
    rd = readiness(ev, reqs)
    if args.write:
        _guard_write(ev.project, ev.w, cls)
        write_results(ev, reqs, _git(ev.project, "rev-parse", "--short", "HEAD") or "-")
        report = {"project": ev.project.name, "profile": profile, "ledger": ev.ledger_cache, "readiness": rd,
                  "results": ev.results, "requests": reqs}
        (ev.results_dir / "evaluation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps({"project": ev.project.name, "profile": profile, "mode": ev.policy["enforcement"]["mode"],
                          "ledger": ev.ledger_cache, "readiness": rd, "results": ev.results, "requests": reqs}, indent=2))
        return _exit(ev)
    mode = "blocking" if blocking_now(ev.policy) else f"warn-only until {ev.policy['enforcement']['until']}"
    print(f"evaluate {ev.project.name} ({profile}, {mode})")
    for x in ev.results:
        print(f"  {x['status'].upper():10} {x['gate']:3} {x['check']:12} {x['subject']:22} {x['evidence']}")
    print("ledger:")
    for sid, l in ev.ledger_cache.items():
        print(f"  {sid:22} {l['state']:10} entry gate {l['entry_gate']}")
    print("readiness:")
    for h, r in rd.items():
        print(f"  {h:4} open requests {r['open_requests']}, failing {', '.join(r['failing_checks']) or 'none'}; next: {r['next']}")
    done = {x["check"] for x in ev.results}
    n2 = sum(1 for c in ev.policy["checks"] if c["runner"] == "phase-2" and c["id"] not in done)
    print(f"not-run: {n2} checks need phase 2 runners (lint, walkthroughs, critic); map project scripts under `runs`")
    return _exit(ev)


def cmd_plan(args) -> int:
    ev, reqs, profile, _cls = _evaluate(args)
    steps = build_plan(ev, reqs)
    if args.json:
        print(json.dumps(steps, indent=2))
        return 0
    print(f"plan {ev.project.name} ({profile}): {len(steps)} steps; same group number = can run in parallel")
    for i, s in enumerate(steps, 1):
        flag = "blocking" if s["blocking"] else "advisory"
        then = f" then {', '.join(s['then'])}" if s["then"] else ""
        print(f"  {i:2}. [g{s['group']}] {s['to']}{then} -> {s['need']} for {s['subject']} ({flag}; resume {s['resume']})")
    return 0


def cmd_status(args) -> int:
    ev, reqs, profile, _cls = _evaluate(args)
    states: dict[str, int] = {}
    for l in ev.ledger_cache.values():
        states[l["state"]] = states.get(l["state"], 0) + 1
    fails = sum(1 for x in ev.results if x["status"] == "fail")
    print(f"design-harness {ev.project.name} ({profile}): {len(ev.ledger_cache)} screens "
          f"[{', '.join(f'{k} {v}' for k, v in sorted(states.items())) or 'none'}], {fails} failing checks, "
          f"{len(reqs)} requests, mode {ev.policy['enforcement']['mode']}")
    return 0


def cmd_call(args) -> int:
    policy = load_policy()
    harness, _, routine = args.routine.partition(".")
    if routine not in policy["routines"].get(harness, []):
        print(f"design-harness: unknown routine {args.routine}", file=sys.stderr)
        return 2
    project = resolve_project(args.project)
    wiring = load_wiring(project, policy)
    _p, cls = resolve_profile(project, policy, args.profile)
    _guard_write(project, wiring, cls)
    rec = append_request(project / wiring["results_dir"],
                         {"from_check": args.from_check, "to": args.routine, "need": args.need or "-",
                          "subject": args.subject, "blocking": bool(args.blocking), "resume": None},
                         policy["defaults"]["loop_guard"])
    print(json.dumps(rec))
    if rec.get("escalate"):
        print("loop guard: this request has opened three times for this subject; ask a person", file=sys.stderr)
    return 0


# ---------------------------------------------------------------- self-test

def cmd_run(args) -> int:
    """Run the project scripts mapped under `runs`; keep each result for evaluate."""
    project = resolve_project(args.project)
    policy = load_policy()
    wiring = load_wiring(project, policy)
    errs = runs_errors(policy, wiring)
    if errs:
        print("\n".join(f"wiring: {e}" for e in errs))
        return 2
    scripts = [s for s in runs_map(wiring) if not args.only or s in args.only]
    if not scripts:
        print("run: no scripts mapped under `runs` in .design-harness.json")
        return 2
    results = project / wiring["results_dir"]
    results.mkdir(parents=True, exist_ok=True)
    if not (results / ".gitignore").is_file():
        _exclude_locally(project, wiring["results_dir"])
    last = load_runs(results)
    worst = 0
    for script in scripts:
        rec = run_script(project, script, args.timeout)
        last[script] = rec
        checks = ", ".join(runs_map(wiring)[script]["checks"])
        print(f"  {'PASS' if rec['exit'] == 0 else 'FAIL'} {script:20} {rec['seconds']:>7}s  covers {checks}")
        if rec["exit"]:
            print("    " + rec["tail"].replace("\n", "\n    "))
            worst = 1
    (results / RUNS_FILE).write_text(json.dumps(last, indent=2) + "\n", encoding="utf-8")
    print(f"run: {len(scripts)} scripts; results kept in {wiring['results_dir']}/{RUNS_FILE} for evaluate")
    return worst


def cmd_render(args) -> int:
    """Write README.md beside each brief, an overview, and intent.md; without --write, list stale files (exit 1)."""
    project = resolve_project(args.project)
    policy = load_policy()
    wiring = load_wiring(project, policy)
    files = render_files(project, wiring["design_dir"])
    stale = [p for p, text in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    if args.write:
        for p in stale:
            p.write_text(files[p], encoding="utf-8")
    for p in stale:
        print(f"{'wrote' if args.write else 'stale'} {p.relative_to(project)}")
    print(f"render: {len(files)} files, {len(stale)} {'updated' if args.write else 'out of date'}")
    return 0 if args.write or not stale else 1


IA_RUBRIC = """You are reviewing an app's information architecture cold. You did not design it, and you have
not seen why anything is the way it is. Try to break it. Use only what is in this bundle.

For each question, give findings with the place or screen they are about, what goes wrong for a
person, and how bad it is (high: someone can't finish a job; medium: they slow down or guess;
low: friction). Prefer few, sharp findings over many soft ones.

1. Lost: for each job, where would someone new start, and where would they get lost?
2. Dead weight: what place, screen element, state text or word drives no action, so could go?
3. Tighten: what would you merge, fold, move or rename so the structure is smaller and clearer?
4. Confusable: which two labels could a new person mix up (IA-07)?
5. Dead ends: in which flow step does the person have no clear way on, or no way back after a failure?
6. Model vs screens: which thing in the object model has no home on a screen, or which screen shows
   something the model doesn't name?

Write the answer as YAML in design/reviews/IA-<date>.yaml:
  bundle: <the fingerprint at the top of this bundle>
  reviewer: <who or what reviewed, and that it had no other context>
  findings:
    - id: FND-0001
      question: 1
      about: NAV-tasks
      finding: one or two sentences
      severity: high | medium | low
      status: open
"""


CITE_RUBRIC = """You are checking whether research supports the decisions that cite it. You did not make
these decisions and you have not seen why they were made. Use only what is in this bundle.

For each numbered pair, read the decision, then the insight it cites (its finding, evidence, method and
strength). Judge only whether the insight, as written, is a reason for that decision:
  supports: the insight is a direct reason for the decision
  partly: it bears on the decision, but the decision goes further than the insight says
  unrelated: the insight is about something else; the decision needs other evidence
  contradicts: the insight argues against the decision
Do not judge whether the decision is good. A weak insight can still support a decision; its strength is
checked elsewhere.

Write the answer as YAML in design/reviews/CITE-<date>.yaml:
  bundle: <the fingerprint at the top of this bundle>
  reviewer: <who or what reviewed, and that it had no other context>
  verdicts:
    - pair: 1
      screen: SCR-notes
      insight: INS-0006
      verdict: supports | partly | unrelated | contradicts
      note: one sentence on why
"""

INTENT_RUBRIC = """You are checking whether each screen of an app serves what the app is for. You did not design
it and you have not seen why anything is the way it is. Use only what is in this bundle: the intent
(what the app is, what it isn't, the outcomes it wants, its principles and non-goals), then each
screen's purpose, tasks and what the built screen actually shows.

For each screen, judge:
  serves: it moves an outcome forward and keeps to the principles
  drifts: it spends attention on something no outcome asks for, or a principle is bent
  conflicts: it does something the app says it isn't, or a non-goal
Name the intent items (INT-xx) your verdict rests on. Prefer the screen as built over its brief when
they differ, and say so. The crawl runs on sample data: placeholder dates (1970), empty lists and
test names are the sample, not the design. Judge what the screen is built to show, and note a
sample that hid something instead of counting it against the screen.

Write the answer as YAML in design/reviews/INTENT-<date>.yaml:
  bundle: <the fingerprint at the top of this bundle>
  reviewer: <who or what reviewed, and that it had no other context>
  verdicts:
    - screen: SCR-home
      verdict: serves | drifts | conflicts
      against: [INT-01, INT-05]
      note: one or two sentences, with what on screen shows it
"""


def cite_pairs(design: Path) -> list[dict]:
    """Every (screen, decision, cited insight) in the briefs, in a stable order."""
    lk = render_lookups(design)
    pairs = []
    for sid, sc in sorted(lk["screens"].items()):
        for dec in sc["fm"].get("decisions") or []:
            if not isinstance(dec, dict):
                continue
            for c in _ids(dec.get("cites")):
                if c in lk["ins"]:
                    pairs.append({"screen": sid, "decision": str(dec.get("decision", "")), "insight": c, "ins": lk["ins"][c]})
    return pairs


def cite_fingerprint(design: Path) -> str:
    """What a citation review looked at: each decision and the insight it cites."""
    rows = [json.dumps([p["screen"], p["decision"], p["insight"], {k: p["ins"].get(k) for k in ("finding", "evidence", "method", "strength")}],
                       sort_keys=True, default=str) for p in cite_pairs(design)]
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()[:12]


def intent_fingerprint(design: Path, crawl: dict | None = None) -> str:
    """What an intent review looked at: the intent, each brief's purpose and tasks, and the screens as built."""
    f = design / "intent.yaml"
    parts = [f.read_text(encoding="utf-8") if f.is_file() else ""]
    for d in sorted((design / "screens").glob("SCR-*")):
        fm = frontmatter((d / "brief.md").read_text(encoding="utf-8")) if (d / "brief.md").is_file() else None
        if fm:
            parts.append(json.dumps({k: fm.get(k) for k in ("id", "nav", "experience_purpose", "jobs", "tasks", "out_of_scope")}, sort_keys=True, default=str))
    # The built screens count too, but not when they were measured: only what they show.
    for pg in sorted((crawl or {}).get("pages") or [], key=lambda x: str(x.get("route"))):
        if isinstance(pg, dict):
            parts.append(str(pg.get("route")) + "\n" + str(pg.get("text") or ""))
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()[:12]


def _latest_review(design: Path, prefix: str) -> tuple[str, dict] | None:
    found = []
    for f in sorted((design / "reviews").glob(f"{prefix}-*.y*ml")):
        d = _read_yaml(f)
        if isinstance(d, dict):
            found.append((f.name, d))
    return found[-1] if found else None


def cite_bundle(design: Path) -> tuple[str, str]:
    fp = cite_fingerprint(design)
    out = [f"# Citation review bundle\n\nbundle: {fp}\n", CITE_RUBRIC, "## Pairs\n"]
    for i, p in enumerate(cite_pairs(design), 1):
        ins = p["ins"]
        out += [f"### {i}. {p['screen']} cites {p['insight']}", "",
                f"Decision: {p['decision']}", "",
                f"Insight finding: {ins.get('finding')}",
                f"Evidence: {', '.join(map(str, ins.get('evidence') or [])) if isinstance(ins.get('evidence'), list) else ins.get('evidence')}",
                f"Method: {ins.get('method')}; strength: {ins.get('strength', 'E1')}; about: {ins.get('segment')}", ""]
    return fp, "\n".join(out)


def intent_bundle(design: Path, results: Path) -> tuple[str, str]:
    crawl = load_measured(results).get("crawl")
    fp = intent_fingerprint(design, crawl)
    lk = render_lookups(design)
    intent = _read_yaml(design / "intent.yaml") if (design / "intent.yaml").is_file() else {}
    intent = intent if isinstance(intent, dict) else {}
    concept = intent.get("concept") or {}
    out = [f"# Intent review bundle\n\nbundle: {fp}\n", INTENT_RUBRIC, "## The intent\n",
           f"It is: {concept.get('is')} ({concept.get('kind')})", "", "It is not:"]
    out += [f"- {x.get('id')}: {x.get('statement')}; instead: {x.get('instead')}" for x in concept.get("is_not") or [] if isinstance(x, dict)]
    for part, title in (("outcomes", "Outcomes"), ("principles", "Principles"), ("non_goals", "Non-goals")):
        out += ["", f"{title}:"]
        out += [f"- {x.get('id')}: {x.get('statement')}" for x in intent.get(part) or [] if isinstance(x, dict)]
    pages = {route_shape(pg.get("route")): pg for pg in (crawl or {}).get("pages") or [] if isinstance(pg, dict)}
    out += ["", "## Screens", ""]
    for sid, sc in sorted(lk["screens"].items()):
        fm = sc["fm"]
        route = (lk["nav"].get(str(fm.get("nav"))) or {}).get("route")
        pg = pages.get(route_shape(route)) if route else None
        out += [f"### {sid} ({_screen_name(lk, fm)[0]})", "",
                f"Purpose: {fm.get('experience_purpose')}; jobs: " + "; ".join(_job_sentence(lk, j) for j in _ids(fm.get("jobs"))),
                "Tasks: " + "; ".join(str(t.get("goal")) for t in fm.get("tasks") or [] if isinstance(t, dict)),
                "Out of scope: " + "; ".join(map(str, fm.get("out_of_scope") or [])), "",
                "What the built screen shows (its visible text, from the crawl):", "",
                "```", (str(pg.get("text") or "").strip()[:2500] if pg else "(not measured: run the project's measure script)"), "```", ""]
    return fp, "\n".join(out)


def cmd_critic(args) -> int:
    """Write a review bundle for a fresh-context critic: the structure only, never the maker's reasoning."""
    project = resolve_project(args.project)
    wiring = load_wiring(project, load_policy())
    design = project / wiring["design_dir"]
    if args.lens in ("cite", "intent"):
        fp, text = cite_bundle(design) if args.lens == "cite" else intent_bundle(design, project / wiring["results_dir"])
        target = project / wiring["results_dir"] / "critic" / args.lens / "bundle.md"
        if args.write:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            print(f"wrote {target.relative_to(project)} (bundle {fp}); give it to a fresh session, then save its YAML in "
                  f"{wiring['design_dir']}/reviews/")
        else:
            print(text)
        return 0
    if args.lens != "ia":
        print("lenses: ia, cite, intent", file=sys.stderr)
        return 2
    ia = analyse_ia(design, list(wiring.get("routes") or []))
    lk = ia["lk"]
    fp = ia_fingerprint(design)
    out = [f"# IA review bundle\n\nbundle: {fp}\n", IA_RUBRIC, "## Places (sitemap)\n"]
    def tree(parent: str | None, depth: int) -> None:
        for nid, n in lk["nav"].items():
            if (n.get("parent") or None) == parent:
                out.append(f"{'  ' * depth}- {nid}: \"{n.get('label')}\" at {n.get('route')}, for: "
                           + "; ".join(_job_sentence(lk, j) for j in _ids(n.get("serves"))))
                tree(nid, depth + 1)
    tree(None, 0)
    out += ["", "## Things in the app (object model)", ""]
    out += [f"- {oid}: \"{o.get('label')}\"; actions: {', '.join(map(str, o.get('actions') or []))}" for oid, o in lk["objects"].items()]
    vdata = _read_yaml(design / "model" / "vocabulary.yaml") if (design / "model" / "vocabulary.yaml").is_file() else {}
    out += ["", "## Words (vocabulary)", ""]
    out += [f"- {t.get('term')} (never: {', '.join(map(str, t.get('banned') or []))})" for t in (vdata or {}).get("terms") or [] if isinstance(t, dict)]
    out += ["", "## Screens", ""]
    for sid, s in lk["screens"].items():
        fm = s["fm"]
        out += [f"### {sid} ({_screen_name(lk, fm)[0]})", "",
                "Tasks: " + "; ".join(str(t.get("goal")) for t in fm.get("tasks") or [] if isinstance(t, dict)),
                "Elements: " + "; ".join(", ".join(f"{k}: {v}" for k, v in e.items() if k != "drives") for e in fm.get("required_elements") or [] if isinstance(e, dict)),
                "States: " + "; ".join(f"{k}: {v}" for k, v in (fm.get("states") or {}).items()),
                "Goes to: " + ", ".join(_ids(fm.get("exit"))), ""]
    out += ["## Flows", "", render_flows(ia).split("# Flows", 1)[1]]
    text = "\n".join(out)
    target = project / wiring["results_dir"] / "critic" / "ia" / "bundle.md"
    if args.write:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        print(f"wrote {target.relative_to(project)} (bundle {fp}); give it to a fresh session, then save its YAML in "
              f"{wiring['design_dir']}/reviews/")
    else:
        print(text)
    return 0


def load_corrections(design: Path) -> list[dict]:
    f = design / "corrections.yaml"
    data = _read_yaml(f) if f.is_file() else None
    return [r for r in (data or {}).get("corrections") or [] if isinstance(r, dict)] if isinstance(data, dict) else []


def route_for(check: str, evidence: str, policy: dict) -> str:
    """Which owner a finding goes to, by the policy's correction routes. A finding about intent goes to a person only."""
    routes = (policy.get("corrections") or {}).get("routes") or {}
    for rule in routes.get("rules") or []:
        if check in rule.get("checks", []) and (not rule.get("when") or re.search(rule["when"], evidence)):
            return str(rule["route"])
    return str(routes.get("default", "brief"))


def finding_keys(results: list[dict], policy: dict, design: Path) -> dict[str, dict]:
    """The findings a correction record must exist for: the routed checks that didn't pass, and open review findings."""
    routed = set((policy.get("corrections") or {}).get("checks") or [])
    out: dict[str, dict] = {}
    for x in results:
        if x["check"] in routed and x["status"] in ("fail", "warn") and "measure again" not in x["evidence"] and "review again" not in x["evidence"]:
            out[f"{x['check']} {x['subject']}"] = {"check": x["check"], "subject": x["subject"], "evidence": x["evidence"]}
    last = _latest_review(design, "IA")
    if last:
        for fnd in last[1].get("findings") or []:
            if isinstance(fnd, dict) and fnd.get("status", "open") == "open" and fnd.get("severity") in ("high", "medium"):
                out[f"IA-17 {fnd.get('id')}"] = {"check": "IA-17", "subject": str(fnd.get("about")), "evidence": str(fnd.get("finding"))}
    return out


OWNER = {"build": "an agent, as a pull request", "brief": "a person, on a decision card", "research": "ux.research",
         "intent": "the owner only; agents never change the intent"}


def cmd_correct(args) -> int:
    """Turn the evaluation's findings into correction records, each routed to who can act on it."""
    project = resolve_project(args.project)
    policy = load_policy()
    wiring = load_wiring(project, policy)
    ev = Eval(project, policy, wiring)
    ev.run()
    design = project / wiring["design_dir"]
    recs = load_corrections(design)
    found = finding_keys(ev.results, policy, design)
    today = _dt.date.today().isoformat()
    have = {r.get("key"): r for r in recs}
    n = max([int(str(r.get("id", "COR-0"))[4:] or 0) for r in recs if str(r.get("id", "")).startswith("COR-")] + [0])
    added, closed = 0, 0
    for key, f in found.items():
        if key in have:
            have[key]["evidence"] = f["evidence"][:400]
            continue
        n += 1
        route = route_for(f["check"], f["evidence"], policy)
        recs.append({"id": f"COR-{n:04d}", "key": key, "check": f["check"], "subject": f["subject"], "route": route,
                     "owner": OWNER.get(route, route), "status": "open", "opened": today, "evidence": f["evidence"][:400]})
        added += 1
    for r in recs:
        if r.get("status", "open") == "open" and r.get("key") not in found:
            r["status"], r["closed"] = "resolved", today
            closed += 1
    head = ("# Correction records (validity step 3, check INT-03). Written by `design-harness.py correct`; one per finding,\n"
            "# routed by the policy's `corrections.routes`. A person may change a route or set status: wontfix with a reason.\n"
            "# Records routed to intent are for the owner alone: agents never change the intent.\n")
    # Plain YAML by hand, so no YAML library is needed: every value is a scalar, quoted as JSON (valid YAML).
    lines = ["corrections:"]
    for r in recs:
        for i, (k, v) in enumerate(r.items()):
            lines.append(f"{'  - ' if i == 0 else '    '}{k}: {json.dumps(v, ensure_ascii=False) if isinstance(v, str) else v}")
    text = head + "\n".join(lines) + "\n"
    if args.write:
        (design / "corrections.yaml").write_text(text, encoding="utf-8")
        by = {}
        for r in recs:
            if r.get("status") == "open":
                by[r["route"]] = by.get(r["route"], 0) + 1
        print(f"{added} new, {closed} resolved; open by route: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
    else:
        print(text)
    return 0


# -- deliberate breaks: prove each validity check catches the fault it is for
RANK = {"pass": 0, "skip": 0, "human-only": 1, "warn": 2, "fail": 3}


def _jload(f: Path) -> Any:
    return json.loads(f.read_text(encoding="utf-8"))


def _jsave(f: Path, data: Any) -> None:
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str), encoding="utf-8")  # JSON is valid YAML too


def _fault_set(design: Path, measured: Path) -> list[tuple[str, str, Any]]:
    """(name, target check, break(tmp_design, tmp_measured) -> what it did, or None when it doesn't apply)."""
    def crawl(md: Path) -> tuple[Path, dict]:
        f = md / "crawl.json"
        return f, _jload(f)

    def route_extra(_d, md):
        f = md / "routes.json"
        r = _jload(f)
        r["routes"] = [*r.get("routes", []), "/harness-fault"]
        _jsave(f, r)
        return "the code answers /harness-fault, which no sitemap place has"

    def unreachable(_d, md):
        f, c = crawl(md)
        pg = next((p for p in c.get("pages", [])[1:] if p.get("depth") is not None), None)
        if not pg:
            return None
        pg["depth"] = None
        _jsave(f, c)
        return f"{pg.get('route')} no longer reachable by clicking"

    def no_way_back(_d, md):
        f, c = crawl(md)
        pg = next((p for p in c.get("pages", [])[1:] if p.get("way_back")), None)
        if not pg:
            return None
        pg["way_back"] = False
        _jsave(f, c)
        return f"{pg.get('route')} lost its way back"

    def banned_word(d, md):
        terms = (_read_yaml(d / "model" / "vocabulary.yaml") or {}).get("terms") or []
        word = next((str(b) for t in terms if isinstance(t, dict) for b in t.get("banned") or []), None)
        if not word:
            return None
        f, c = crawl(md)
        c["pages"][0]["text"] = f"{c['pages'][0].get('text', '')} {word}"
        _jsave(f, c)
        return f"banned word \"{word}\" shown on {c['pages'][0].get('route')}"

    def element_gone(_d, md):
        f, c = crawl(md)
        for pg in c.get("pages", []):
            pg["text"], pg["names"] = "", []
        _jsave(f, c)
        return "every screen's text and names emptied"

    def flows(md: Path, kind: str) -> list[Path]:
        return [x for x in sorted((md / "flows").glob("*.json")) if (_jload(x).get("kind", "walk") == kind)] if (md / "flows").is_dir() else []

    def flow_failed(_d, md):
        fs = [x for x in flows(md, "walk") if _jload(x).get("status") == "passed"]
        if not fs:
            return None
        r = _jload(fs[0])
        r["status"], r["error"] = "failed", "harness fault"
        _jsave(fs[0], r)
        return f"{r.get('flow')} walk failed"

    def flow_jump(_d, md):
        fs = [x for x in flows(md, "walk") if _jload(x).get("status") == "passed" and not _jload(x).get("jumps")]
        if not fs:
            return None
        r = _jload(fs[0])
        r["jumps"] = ["/harness-fault opened by address"]
        _jsave(fs[0], r)
        return f"{r.get('flow')} opened a place by address"

    def failure_gone(_d, md):
        fs = flows(md, "failure")
        if not fs:
            return None
        fs[0].unlink()
        return f"{fs[0].name} deleted"

    def failure_stuck(_d, md):
        fs = [x for x in flows(md, "failure") if _jload(x).get("status") == "passed"]
        if not fs:
            return None
        r = _jload(fs[0])
        r["status"] = "failed"
        _jsave(fs[0], r)
        return f"{fs[0].name}: the person could not recover"

    def review(d: Path, prefix: str, frm: str, to: str):
        last = _latest_review(d, prefix)
        if not last:
            return None
        name, rev = last
        v = next((x for x in rev.get("verdicts") or [] if isinstance(x, dict) and x.get("verdict") == frm), None)
        if not v:
            return None
        v["verdict"] = to
        _jsave(d / "reviews" / name, rev)
        return f"{name}: {v.get('screen')} {v.get('insight', '')} {frm} -> {to}".replace("  ", " ")

    def review_stale(d, _md):
        last = _latest_review(d, "CITE")
        if not last:
            return None
        name, rev = last
        rev["bundle"] = "harness-fault"
        _jsave(d / "reviews" / name, rev)
        return f"{name} written for another bundle"

    def is_not_gone(d, _md):
        f = d / "intent.yaml"
        data = _read_yaml(f) if f.is_file() else None
        if not isinstance(data, dict) or not isinstance(data.get("concept"), dict):
            return None
        data["concept"]["is_not"] = []
        _jsave(f, data)
        return "the intent no longer says what the project isn't"

    def records_gone(d, _md):
        f = d / "corrections.yaml"
        if not f.is_file():
            return None
        f.unlink()
        return "corrections.yaml deleted"

    return [
        ("control", "*", lambda _d, _m: "nothing broken: no check may change"),
        ("route-extra", "IA-18", route_extra), ("unreachable", "IA-19", unreachable), ("no-way-back", "IA-19", no_way_back),
        ("banned-word", "CD-13", banned_word), ("elements-gone", "UX-16", element_gone), ("flow-failed", "UX-17", flow_failed),
        ("flow-jump", "UX-17", flow_jump), ("failure-missing", "UX-18", failure_gone), ("failure-stuck", "UX-18", failure_stuck),
        ("cite-unrelated", "UR-21", lambda d, _m: review(d, "CITE", "supports", "unrelated")),
        ("cite-stale", "UR-21", review_stale),
        ("intent-conflicts", "UX-19", lambda d, _m: review(d, "INTENT", "serves", "conflicts")),
        ("is-not-gone", "INT-01", is_not_gone), ("records-gone", "INT-03", records_gone)]


def run_faults(project: Path, policy: dict, wiring: dict, only: str | None = None) -> list[dict]:
    """Copy the design and measured results, break one thing at a time, and see whether its check notices."""
    import shutil
    import tempfile
    out = []
    with tempfile.TemporaryDirectory(prefix="dh-faults-") as tmp:
        base = Path(tmp) / "base"
        (base / wiring["results_dir"]).mkdir(parents=True)
        shutil.copytree(project / wiring["design_dir"], base / wiring["design_dir"])
        src = project / wiring["results_dir"] / MEASURED_DIR
        if src.is_dir():
            shutil.copytree(src, base / wiring["results_dir"] / MEASURED_DIR)
        def evaluate(root: Path) -> dict:
            ev = Eval(root, policy, wiring)
            ev.run()
            return {(x["check"], x["subject"]): x for x in ev.results}
        before = evaluate(base)
        faults = _fault_set(project / wiring["design_dir"], src)
        tested = {c for _n, c, _b in faults if c != "*"}  # the control watches these (C0 reads the folder's name)
        for name, check, brk in faults:
            if only and name != only:
                continue
            case = Path(tmp) / name
            shutil.copytree(base, case)
            try:
                did = brk(case / wiring["design_dir"], case / wiring["results_dir"] / MEASURED_DIR)
            except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
                did = None
                why = f"could not apply: {exc}"
            else:
                why = "nothing in this project to break for it"
            if did is None:
                out.append({"fault": name, "check": check, "result": "skip", "detail": why})
                continue
            after = evaluate(case)
            hit = []
            for k, a in after.items():
                if k[0] != check and not (check == "*" and k[0] in tested):
                    continue
                b = before.get(k)
                worse = RANK.get(a["status"], 0) > RANK.get((b or {}).get("status", "pass"), 0)
                new = a["status"] != "pass" and b is not None and a["evidence"] != b["evidence"]
                if worse or new:
                    hit.append(f"{k[0]} {k[1]} {(b or {}).get('status', 'none')} -> {a['status']}" + ("" if check != "*" else f": {(b or {}).get('evidence', '')[:80]} | {a['evidence'][:80]}"))
            if check == "*":  # the control: any change is a check that flickers on its own
                out.append({"fault": name, "check": "all", "result": "missed" if hit else "caught", "detail": did, "seen": hit[:3]})
                continue
            out.append({"fault": name, "check": check, "result": "caught" if hit else "missed", "detail": did,
                        "seen": hit[:3]})
    return out


def cmd_faults(args) -> int:
    """Deliberate breaks on a throwaway copy. Exit 1 when a check misses the fault it exists for."""
    project = resolve_project(args.project)
    policy = load_policy()
    wiring = load_wiring(project, policy)
    res = run_faults(project, policy, wiring, args.only)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        for r in res:
            print(f"{r['result'].upper():7} {r['check']:6} {r['fault']:17} {r['detail']}"
                  + (f"  [{'; '.join(r['seen'])}]" if r.get("seen") else ""))
        n = {k: sum(1 for r in res if r["result"] == k) for k in ("caught", "missed", "skip")}
        print(f"\n{n['caught']} caught, {n['missed']} missed, {n['skip']} not applicable to this project")
    return 1 if any(r["result"] == "missed" for r in res) else 0


def cmd_confirm(args) -> int:
    """For a person only: mark the intent as theirs, against the concept as it stands now."""
    project = resolve_project(args.project)
    wiring = load_wiring(project, load_policy())
    path = project / wiring["design_dir"] / "intent.yaml"
    if not path.is_file():
        print(f"no {path.relative_to(project)}", file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")
    data = _read_yaml(path) or {}
    fp = concept_print(data.get("concept"))
    if not re.search(r"(?m)^origin:", text):
        print("intent.yaml has no origin line", file=sys.stderr)
        return 1
    text = re.sub(r"(?m)^confirmed_concept:.*\n", "", text)
    text = re.sub(r"(?m)^origin:.*$", f"origin: authored\nconfirmed_concept: {fp}   # set by `confirm`; a person's step", text, count=1)
    path.write_text(text, encoding="utf-8")
    print(f"confirmed {path.relative_to(project)} against concept {fp}; run `render --write` to update intent.md")
    return 0


def self_test() -> int:
    fails: list[str] = []

    def ok(cond: bool, name: str) -> None:
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails.append(name)

    policy = load_policy()
    ok(check_policy(policy) == [], "policy is internally consistent")
    sample = "a: 1\nb:\n  - x\n  - y: 2\n    z: [p, q]\nc: {k: v}\nd: 'quoted # not a comment'  # comment\n"
    ok(yaml_subset(sample) == {"a": 1, "b": ["x", {"y": 2, "z": ["p", "q"]}], "c": {"k": "v"},
                               "d": "quoted # not a comment"}, "yaml subset reader")
    ok(yaml_subset("a: 'it''s'\nb: \"say \\\"hi\\\" # still text\"  # comment\n") == {"a": "it's", "b": 'say "hi" # still text'},
       "yaml subset reader unescapes quotes")
    try:
        import yaml  # type: ignore

        for f in sorted(TEMPLATES.rglob("*.yaml")):
            ok(json.dumps(yaml.safe_load(f.read_text()), default=str) == json.dumps(yaml_subset(f.read_text()), default=str),
               f"subset matches PyYAML on {f.name}")
        brief = (TEMPLATES / "screens" / "SCR-example" / "brief.md").read_text()
        body = brief[3:brief.find("\n---", 3)]
        ok(yaml.safe_load(body) == yaml_subset(body), "subset matches PyYAML on the brief template")
    except ImportError:
        print("SKIP PyYAML not installed; subset reader tested alone")

    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "proj"
        shutil.copytree(TEMPLATES, proj / "design", ignore=shutil.ignore_patterns("context.md"))
        (proj / "README.md").write_text("# Sample\n\nA planner tool.\n")
        (proj / "tokens").mkdir()
        (proj / "tokens" / "color.tokens.json").write_text('{"color": {"bg": {"$value": "#fff", "$type": "color"}}}')
        (proj / "contracts").mkdir()
        (proj / "contracts" / "button.contract.json").write_text('{"name": "Button"}')
        scr = proj / "design" / "screens" / "SCR-example"
        (scr / "fixtures").mkdir()
        (scr / "fixtures" / "typical.json").write_text("[]")
        (scr / "walkthroughs").mkdir()
        for i in (1, 2, 3):
            (scr / "walkthroughs" / f"task{i}.spec.ts").write_text("// stub\n")
        wiring = load_wiring(proj, policy)
        ev = Eval(proj, policy, wiring)
        ev.run()
        st = {(x["check"], x["subject"]): x["status"] for x in ev.results}
        for c in ("UR-02", "DS-0.1", "DS-0.5", "IA-01", "IA-02"):
            ok(st.get((c, "project")) == "pass", f"template project passes {c}")
        for c in ("UX-01", "UR-03", "UR-04", "UI-09", "CD-11", "UX-08", "UX-12", "UX-02"):
            ok(st.get((c, "SCR-example")) == "pass", f"template brief passes {c}")
        ok(st.get(("C0-DIGEST", "project")) == "fail", "missing context digest fails C0")
        # Validity checks (Sean 2026-12-10): do intent, research and decisions hold up, not just exist.
        ok(st.get(("INT-01", "project")) == "warn", "an inferred intent warns until a person confirms it")
        for c in ("INT-02", "UR-13", "UR-14", "UR-15", "UR-16", "UR-19", "IA-12", "IA-13", "IA-14", "IA-15", "IA-16"):
            ok(st.get((c, "project")) == "pass", f"template project passes {c}")
        ur18 = next(x for x in ev.results if x["check"] == "UR-18")["evidence"]
        ok("3 candidates screened; needs 20" in ur18 and "1 niche rivals" in ur18,
           "a search that stays with a few popular tools is flagged")
        loose = json.loads(json.dumps(policy))
        loose["defaults"]["competition"].update(min_considered=3, min_niche=1)
        ok(next(x for x in (lambda e: (e.run(), e.results)[1])(Eval(proj, loose, wiring)) if x["check"] == "UR-18")["status"] == "pass",
           "a wide enough search passes UR-18")
        compf = proj / "design" / "competition.yaml"
        comp_text = compf.read_text()
        compf.write_text(comp_text.replace("jobs:                            # each job's", "  - id: RIV-03\n    name: Small tool\n    pricing: open-source\n"
                                           "    reach: niche\n    price: free\n    status: active\n    checked: 2026-12-10\n    source: https://example.com/small\n"
                                           "    cells: {blocked-view: full, inline-status: full}\njobs:                            # each job's"))
        evn = Eval(proj, policy, wiring)
        evn.run()
        ok("free 3.0 (RIV-03)" in next(x for x in evn.results if x["check"] == "UR-19")["evidence"],
           "a tool the feature map lacks is scored from its own cells")
        compf.write_text(comp_text)
        ok(st.get(("IA-17", "project")) == "warn", "an IA with no adversarial review warns")
        site = proj / "design" / "model" / "sitemap.yaml"
        site_text = site.read_text()
        site.write_text(site_text + "  - id: NAV-lost\n    route: /lost\n    label: Home\n    serves: []\n    parent: NAV-gone\n    label_source: INS-0001\n")
        evi = Eval(proj, policy, wiring)
        evi.run()
        si = {x["check"]: x["evidence"] for x in evi.results if x["subject"] == "project"}
        ok("NAV-lost parent NAV-gone" in si["IA-12"], "a reference to a missing place is caught")
        ok("NAV-lost serves no job" in si["IA-14"], "a place that serves no job is dead weight")
        ok("can't be reached" in si["IA-13"], "a place nothing leads to is a gap")
        ok('label "home" used by' in si["IA-15"], "a repeated label is a tightening proposal")
        site.write_text(site_text)
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cmd_critic(argparse.Namespace(project=str(proj), lens="ia", write=False))
        bundle = buf.getvalue()
        ok("Sort by due date" not in bundle and "INS-0001" not in bundle and "bundle: " in bundle,
           "the IA critic bundle carries the structure, never the maker's decisions or sources")
        fp = ia_fingerprint(proj / "design")
        (proj / "design" / "reviews").mkdir(exist_ok=True)
        rev = proj / "design" / "reviews" / "IA-2026-12-10.yaml"
        rev.write_text(f"bundle: {fp}\nreviewer: fresh session\nfindings:\n  - id: FND-0001\n    question: 2\n    about: NAV-home\n"
                       "    finding: x\n    severity: high\n    status: open\n")
        evr = Eval(proj, policy, wiring)
        evr.run()
        r17 = next(x for x in evr.results if x["check"] == "IA-17")["evidence"]
        ok("FND-0001" in r17 and "changed since" not in r17, "an open high finding keeps the IA review open")
        site.write_text(site_text.replace("label: Home", "label: Start"))
        evs = Eval(proj, policy, wiring)
        evs.run()
        ok("changed since" in next(x for x in evs.results if x["check"] == "IA-17")["evidence"], "an IA change makes the review stale")
        site.write_text(site_text)
        rev.unlink()
        ur20 = next(x for x in ev.results if x["check"] == "UR-20")
        ok(ur20["status"] == "warn" and "not decided by a person" in ur20["evidence"], "an agent's verdict is only a recommendation")
        ur19 = next(x for x in ev.results if x["check"] == "UR-19")["evidence"]
        ok("JOB-01: ours 1.5, free 2.5 (RIV-02), paid 3.0 (RIV-01)" in ur19, "jobs are scored against the best free and paid rival")
        fm = proj / "design" / "research" / "feature-map.json"
        fm_text = fm.read_text()
        fm.write_text(fm_text.replace('"free_board": {"v": "partial"', '"free_board": {"v": "full"'))
        evf = Eval(proj, policy, wiring)
        evf.run()
        sf = {x["check"]: x["evidence"] for x in evf.results if x["subject"] == "project"}
        ok("1 of 1 jobs a free rival already does" in sf["UR-19"] and "DIF-01 matched free by RIV-02" in sf["UR-20"],
           "a job a free tool already does, and a differentiator it matches, are flagged")
        fm.write_text(fm_text)
        ur17 = next(x for x in ev.results if x["check"] == "UR-17")
        ok(ur17["status"] == "warn" and ur17["evidence"].startswith("1 of 2") and "ASM-0001" in ur17["evidence"],
           "a decision on an open guess is at risk; one on E2 evidence is not")
        d = proj / "design"
        intent_text = (d / "intent.yaml").read_text()
        ok(cmd_confirm(argparse.Namespace(project=str(proj))) == 0, "a person can confirm the intent")
        ins = d / "insights" / "INS-0001.md"
        ins.write_text(ins.read_text().replace("strength: E2", "strength: E1"))
        asm = d / "assumptions.yaml"
        asm_text = asm.read_text()
        asm.write_text(asm_text.replace("test_by: 2027-01-31", "test_by: 2026-01-31").replace("    pass_rule: 4 of 5 change a status inline without help\n", "")
                       + "  - id: ASM-0002\n    statement: Planners read the board daily\n    owner: Sean\n    test_method: diary study\n"
                         "    sample: 5 planners\n    pass_rule: 4 of 5 open it daily\n    test_by: 2027-03-01\n    status: confirmed\n")
        jobs = d / "model" / "jobs.yaml"
        jobs.write_text(jobs.read_text().replace("serves: [INT-01]", "serves: [INT-03]"))
        evv = Eval(proj, policy, wiring)
        evv.run()
        sv = {(x["check"], x["subject"]): x for x in evv.results}
        ok(sv[("INT-01", "project")]["status"] == "pass", "a confirmed intent passes INT-01")
        (d / "intent.yaml").write_text((d / "intent.yaml").read_text().replace("A board for planning team work", "A chat app"))
        evc = Eval(proj, policy, wiring)
        evc.run()
        ok("concept changed" in next(x for x in evc.results if x["check"] == "INT-01")["evidence"],
           "a changed concept sends the intent back for review")
        (d / "intent.yaml").write_text(intent_text)
        ok(sv[("INT-02", "project")]["status"] == "warn" and "non-goal" in sv[("INT-02", "project")]["evidence"],
           "a job serving a non-goal is caught, as a pilot warning")
        ok(sv[("UR-13", "project")]["status"] == "warn" and "ROLE-example" in sv[("UR-13", "project")]["evidence"],
           "a group described only by the owner's word is flagged")
        ok(sv[("UR-14", "project")]["status"] == "warn" and "ASM-0001" in sv[("UR-14", "project")]["evidence"], "an overdue test is flagged")
        ok("ASM-0001" in sv[("UR-15", "project")]["evidence"], "a test with no pass rule can't run as written")
        ok("ASM-0002 confirmed without a SIG" in sv[("UR-16", "project")]["evidence"], "an agent can't confirm a guess without a SIG")
        ok(sv[("UR-17", "SCR-example")]["evidence"].startswith("2 of 2"), "a decision on the owner's word about others is at risk")
        ok(not any(x["status"] == "fail" for x in evv.results if evv.checks[x["check"]].get("pilot")), "pilot checks never fail")
        asm.write_text(asm.read_text().replace("    status: confirmed\n", "    status: confirmed\n    confirmed_by: SIG-0001\n"))
        evw = Eval(proj, policy, wiring)
        evw.run()
        ok(next(x for x in evw.results if x["check"] == "UR-16")["status"] == "pass", "a SIG backs a confirmation")
        asm.write_text(asm_text)
        ins.write_text(ins.read_text().replace("strength: E1", "strength: E2"))
        jobs.write_text(jobs.read_text().replace("serves: [INT-03]", "serves: [INT-01]"))
        ok(ev.ledger_cache["SCR-example"]["state"] == "specified", "ledger reaches specified")
        files = render_files(proj, wiring["design_dir"])
        page = files.get(scr / "README.md", "")
        ok("When a deadline is near, I want to see what is blocked" in page and "A planner, who keeps work moving" in page
           and "TASK-SCR" not in page and "ROLE-" not in page, "render turns brief codes into words")
        ok("SCR-example/README.md" in files.get(proj / "design" / "screens" / "README.md", ""), "render writes a screen overview")
        comp_page = files.get(proj / "design" / "competition.md", "")
        ok("[Open-source board](https://example.com/repo) 2.5" in comp_page and "not decided" in comp_page
           and "| Spreadsheet template | out |" in comp_page, "render writes the competition in words, with a link to each tool")
        ok("A planner sees what is blocked in one look" in files.get(proj / "design" / "intent.md", "")
           and "When a deadline is near" in files.get(proj / "design" / "intent.md", ""), "render writes the intent with the jobs that serve it")
        found = context_sources(proj, policy)
        write_context(proj, proj / ".design-harness", found)
        ev2 = Eval(proj, policy, wiring)
        ev2.run()
        ok(any(x["check"] == "C0-DIGEST" and x["status"] == "fail" and "empty" in x["evidence"] for x in ev2.results),
           "unfilled digest names its empty sections")
        ctx = proj / ".design-harness" / "context.md"
        text = ctx.read_text()
        for s in CONTEXT_SECTIONS:
            text = text.replace(f"## {s}\n", f"## {s}\n\n- A sourced claim [README.md]\n", 1)
        ctx.write_text(text)
        ev3 = Eval(proj, policy, wiring)
        ev3.run()
        ok(any(x["check"] == "C0-DIGEST" and x["status"] == "pass" for x in ev3.results), "filled, sourced digest passes C0")
        b = scr / "brief.md"
        b.write_text(b.read_text().replace("    cites: [INS-0001]", "    cites: []"))
        (proj / "design" / "flows" / "FLOW-02.yaml").write_text(
            "id: FLOW-02\njob: JOB-01\nsteps:\n  - id: STEP-02.01\n    screen: SCR-ghost\n    action: Review\n")
        ev4 = Eval(proj, policy, wiring)
        ev4.run()
        reqs = derive_requests(ev4)
        ok(any(r["from_check"] == "UR-03" and r["to"] == "ux.find-or-assume" for r in reqs), "uncited decision requests ux.find-or-assume")
        ok(any(r["subject"] == "SCR-ghost" and r["to"] == "ux.brief" for r in reqs), "flow screen without a brief requests ux.brief")
        plan = build_plan(ev, derive_requests(ev))
        ok(plan and plan[0]["subject"] == "project" and plan[0]["to"] == "ops.context", "plan puts project context first")
        res = proj / ".design-harness"
        recs = [append_request(res, {"from_check": "G2", "to": "ds.add-pattern", "need": "gap", "subject": "SCR-x",
                                     "blocking": True}, 3)]
        ok(recs[0]["id"] == "REQ-0001" and recs[0]["status"] == "open", "call writes REQ-0001")
        ok(append_request(res, {"from_check": "G2", "to": "ds.add-pattern", "need": "gap", "subject": "SCR-x",
                                "blocking": True}, 3)["id"] == "REQ-0001", "an open request is not duplicated")
        lines = [json.loads(x) for x in (res / "requests.jsonl").read_text().splitlines()]
        (res / "requests.jsonl").write_text("".join(json.dumps({**x, "status": "closed"}) + "\n" for x in lines)
                                            + json.dumps({**lines[0], "id": "REQ-0002", "status": "closed"}) + "\n")
        third = append_request(res, {"from_check": "G2", "to": "ds.add-pattern", "need": "gap", "subject": "SCR-x",
                                     "blocking": True}, 3)
        ok(third["escalate"] is True, "loop guard escalates the third time")
        (proj / ".git" / "info").mkdir(parents=True)
        _exclude_locally(proj, ".design-harness")
        ok("/.design-harness/" in (proj / ".git" / "info" / "exclude").read_text(), "employer results stay untracked")
        ok(resolve_profile(proj, policy, "personal-solo")[1] in ("local-only", "commit"), "profile what-if resolves")
    with tempfile.TemporaryDirectory() as tmp:
        # A built project with its own research, theme, DS package and app-flow doc, but no harness files.
        own = Path(tmp) / "own"
        (own / "docs" / "research").mkdir(parents=True)
        (own / "docs" / "research" / "interviews.md").write_text("# Interviews\n")
        (own / "APP_FLOW.md").write_text("# App flow\n\nGo to [design](https://www.figma.com/design/AbCdEfGhIjKlMnOpQrStUv/x).\n")
        (own / "src").mkdir()
        (own / "src" / "app-theme.css").write_text(":root {\n" + "".join(f"  --c{i}: #000;\n" for i in range(9)) + "}\n")
        (own / "package.json").write_text(json.dumps({"dependencies": {"@acme/ui": "1", "@acme/tokens": "1"},
                                                      "scripts": {"a11y": "x", "shots": "y", "lint:tokens": "z"}}))
        ev5 = Eval(own, policy, load_wiring(own, policy))
        ev5.run()
        st5 = {x["check"]: x["status"] for x in ev5.results if x["subject"] == "project"}
        ok(all(st5.get(c) == "warn" for c in ("UR-02", "DS-0.1", "DS-0.5", "IA-01", "IA-02")),
           "own-form research, tokens, DS package and app flow warn instead of failing")
        r5 = derive_requests(ev5)
        ok(any(r["to"] == "ux.adopt" and "docs/research/interviews.md" in r["sources"] for r in r5)
           and any(r["to"] == "ds.adopt" and "package @acme/tokens" in r["sources"] for r in r5),
           "plan adopts existing work instead of starting over")
        f5 = context_sources(own, policy)
        ok(f5["runners"] == {"G2": ["lint:tokens"], "G4": ["shots"], "G5": ["a11y"]}, "existing gate runners are found")
        ok(any("AbCdEfGhIjKlMnOpQrStUv" in x for x in f5["links"]), "Figma links in docs become design sources")
        (own / "src" / "app-theme.css").write_text(":root { --a: 1; }\n")
        (own / "package.json").write_text("{}")
        (own / "docs" / "research" / "interviews.md").unlink()
        ev6 = Eval(own, policy, load_wiring(own, policy))
        ev6.run()
        ok({x["check"]: x["status"] for x in ev6.results}.get("DS-0.1") == "fail", "a tiny CSS file is not a token set")
        vend = own / "vendor"
        vend.mkdir()
        pkg = Path(tmp) / "package" / "tokens"
        pkg.mkdir(parents=True)
        (pkg / "global.json").write_text('{"c": {"$value": "#000", "$type": "color"}}')
        (pkg / "figma").mkdir()
        (pkg / "figma" / "snapshot.json").write_text('{"source": "figma"}')
        with tarfile.open(vend / "acme-tokens-1.0.0.tgz", "w:gz") as tar:
            tar.add(Path(tmp) / "package", arcname="package")
        (own / ".design-harness.json").write_text(json.dumps({"tokens": ["pkg:@acme/tokens:tokens/**/*.json"],
                                                              "upstream_ds": ["@acme/ui"],
                                                              "tokens_exclude": ["@acme/tokens/tokens/figma/*"]}))
        ev7 = Eval(own, policy, load_wiring(own, policy))
        ev7.run()
        st7 = {x["check"]: x["status"] for x in ev7.results}
        ok(st7.get("DS-0.1") == "pass", "tokens read from a vendored package tarball")
        ok(st7.get("DS-0.5") == "skip", "contracts owned upstream are a reasoned skip, not a fail")
    with tempfile.TemporaryDirectory() as tmp:
        rp = Path(tmp) / "runs"
        rp.mkdir()
        (rp / "package.json").write_text(json.dumps({"name": "r", "scripts": {"good": "node -e \"process.exit(0)\"",
                                                                             "bad": "node -e \"process.exit(3)\""}}))
        wire = {"runs": {"good": {"checks": ["VD-08"]}, "bad": ["CD-07"], "part": {"checks": ["VD-01"], "partial": True},
                         "walk": {"checks": ["UX-03"], "subject": "SCR-a", "skip_exit": 78},
                         "walk:two": {"checks": ["UX-04"], "subject": ["SCR-b", "SCR-c"]}}}
        (rp / ".design-harness.json").write_text(json.dumps(wire))
        ok(runs_errors(policy, {"runs": {"x": ["NOPE-1"], "y": ["UX-01"]}}) and not runs_errors(policy, wire)
           and runs_errors(policy, {"runs": {"z": {"checks": ["UX-03"], "subject": []}}}),
           "runs wiring refuses unknown and evaluator-owned checks")
        if shutil.which("npm"):
            recs = {s: run_script(rp, s, 120) for s in ("good", "bad")}
            ok(recs["good"]["exit"] == 0 and recs["bad"]["exit"] == 3, "run executes package scripts and keeps exit codes")
        else:
            recs = {"good": {"exit": 0, "commit": ""}, "bad": {"exit": 3, "commit": ""}}
        recs["part"] = {"exit": 0, "commit": ""}
        recs["walk"] = {"exit": 78, "commit": ""}
        recs["walk:two"] = {"exit": 3, "commit": ""}
        res = rp / ".design-harness"
        res.mkdir()
        (res / RUNS_FILE).write_text(json.dumps(recs))
        evr = Eval(rp, policy, load_wiring(rp, policy))
        evr.runs()
        str_ = {x["check"]: x["status"] for x in evr.results}
        ok({k: str_.get(k) for k in ("VD-08", "CD-07", "VD-01")} == {"VD-08": "pass", "CD-07": "fail", "VD-01": "warn"},
           "script results become pass, fail, or partial warn")
        ok(any(x["check"] == "UX-03" and x["subject"] == "SCR-a" and x["status"] == "skip" for x in evr.results),
           "a screen's walkthrough lands on that screen, and a platform skip is a skip, not a pass")
        ok({x["subject"] for x in evr.results if x["check"] == "UX-04" and x["status"] == "fail"} == {"SCR-b", "SCR-c"},
           "a script that walks several screens lands on each of them")
    # Step 2 of validity: the design against what the project measured on its built app.
    with tempfile.TemporaryDirectory() as tmp:
        mp = Path(tmp) / "measured"
        shutil.copytree(TEMPLATES, mp / "design", ignore=shutil.ignore_patterns("context.md"))
        evm = Eval(mp, policy, load_wiring(mp, policy))
        evm.run()
        ev_ = {x["check"]: x["evidence"] for x in evm.results if x["check"] in ("IA-18", "IA-19", "UX-17")}
        ok(all("no measured" in ev_.get("IA-18", "") or "no crawl" in v or "never run" in v for v in ev_.values()) and len(ev_) == 3,
           "with nothing measured, the step-2 checks say what to measure")
        md = mp / ".design-harness" / MEASURED_DIR
        (md / "flows").mkdir(parents=True)
        (md / "routes.json").write_text(json.dumps({"commit": "", "routes": ["/", "/items/:id"]}))
        (md / "crawl.json").write_text(json.dumps({"commit": "", "start": "/", "pages": [
            {"route": "/", "url": "/", "depth": 0, "way_back": True, "names": ["heading Items", "button Update status"],
             "text": "Items\nOverdue first\nOpen record"}]}))
        (md / "flows" / "FLOW-01.json").write_text(json.dumps({"commit": "", "flow": "FLOW-01", "kind": "walk", "status": "passed", "steps": 2}))
        (md / "flows" / "FLOW-01.failure.STEP-01.02.json").write_text(json.dumps(
            {"commit": "", "flow": "FLOW-01", "kind": "failure", "step": "STEP-01.02", "status": "failed", "error": "no retry shown"}))
        evm = Eval(mp, policy, load_wiring(mp, policy))
        evm.run()
        got = {(x["check"], x["subject"]): x for x in evm.results}
        ok("/items/: but the sitemap has no place" in got[("IA-18", "project")]["evidence"], "a route the code answers but the sitemap lacks is found")
        ok(got[("IA-19", "project")]["status"] == "pass", "a place reached in 0 clicks passes reachability")
        ok('"record" (say "item")' in got[("CD-13", "project")]["evidence"], "a banned word on screen is caught, with the word to use")
        u16 = got[("UX-16", "SCR-example")]
        ok(u16["status"] == "warn" and 'field "Search items"' in u16["evidence"] and "2 of 3" in u16["evidence"],
           "a brief element missing from the rendered screen is named")
        ok(got[("UX-17", "FLOW-01")]["status"] == "pass", "a flow run end to end passes")
        ok("no retry shown" in got[("UX-18", "FLOW-01")]["evidence"], "a failure that didn't recover is reported with its reason")
        (md / "flows" / "FLOW-01.json").write_text(json.dumps({"commit": "", "flow": "FLOW-01", "kind": "walk", "status": "passed", "steps": 2,
                                                              "jumps": ["/items/1: no link from the list"], "reached": []}))
        evm = Eval(mp, policy, load_wiring(mp, policy))
        evm.run()
        u17 = next(x for x in evm.results if x["check"] == "UX-17" and x["subject"] == "FLOW-01")
        ok(u17["status"] == "warn" and "opened by address" in u17["evidence"] and "never reached" in u17["evidence"],
           "a flow that jumped by address or skipped steps warns, though it passed")
        ok(element_label({"heading": "greeting with the name"})[2] is None and element_label({"group": "Done, collapsed"})[2] == "Done"
           and element_label({"field": "the box", "find": "Ask anything"})[2] == "Ask anything",
           "element labels: a capitalised label is looked for, a description needs find:")
        ok(route_shape("/projects/:project/settings") == route_shape("/projects/:id/settings/") and route_shape("/c/:chat?x=1") == "/c/:",
           "routes compare by shape, not parameter names")
        fr = {r["fault"]: r["result"] for r in run_faults(mp, policy, load_wiring(mp, policy))}
        ok(fr.get("control") == "caught" and "missed" not in fr.values() and fr.get("route-extra") == "caught"
           and fr.get("banned-word") == "caught", f"deliberate breaks: each check notices its fault, the control stays quiet {fr}")
    # Step 3 of validity: judged checks from fresh-context reviews, and correction records.
    with tempfile.TemporaryDirectory() as tmp:
        jp = Path(tmp) / "judged"
        shutil.copytree(TEMPLATES, jp / "design", ignore=shutil.ignore_patterns("context.md"))
        evj = Eval(jp, policy, load_wiring(jp, policy))
        evj.run()
        gj = {(x["check"], x["subject"]): x for x in evj.results}
        ok(gj[("UR-21", "SCR-example")]["status"] == "warn" and "--lens cite" in gj[("UR-21", "SCR-example")]["evidence"],
           "a cited decision with no citation review says how to get one")
        fp_c, text_c = cite_bundle(jp / "design")
        ok("Sort by due date" in text_c and "INS-0001" in text_c and "rationale" not in text_c.lower(),
           "the citation bundle pairs each decision with its insight, and nothing of the maker's reasoning")
        (jp / "design" / "reviews").mkdir(exist_ok=True)
        (jp / "design" / "reviews" / "CITE-2026-12-10.yaml").write_text(
            f"bundle: {fp_c}\nreviewer: test\nverdicts:\n  - pair: 1\n    screen: SCR-example\n    insight: INS-0001\n"
            "    verdict: unrelated\n    note: about something else\n", encoding="utf-8")
        fp_i, text_i = intent_bundle(jp / "design", jp / ".design-harness")
        ok("It is not:" in text_i and "not measured" in text_i, "the intent bundle carries the intent and says when the screen wasn't measured")
        (jp / "design" / "reviews" / "INTENT-2026-12-10.yaml").write_text(
            f"bundle: {fp_i}\nreviewer: test\nverdicts:\n  - screen: SCR-example\n    verdict: conflicts\n    against: [INT-01]\n"
            "    note: does what it says it isn't\n", encoding="utf-8")
        evj = Eval(jp, policy, load_wiring(jp, policy))
        evj.run()
        gj = {(x["check"], x["subject"]): x for x in evj.results}
        ok(gj[("UR-21", "SCR-example")]["status"] == "warn" and "about something else" in gj[("UR-21", "SCR-example")]["evidence"],
           "a citation judged unrelated is reported with the reviewer's reason (fails once out of the pilot)")
        ok(gj[("UX-19", "SCR-example")]["status"] == "warn" and "conflicts (INT-01)" in gj[("UX-19", "SCR-example")]["evidence"],
           "a screen judged to conflict with the intent is reported with the intent items")
        ok(route_for("UX-19", "conflicts (INT-01)", policy) == "intent" and route_for("UX-19", "drifts", policy) == "brief"
           and route_for("UR-21", "x", policy) == "research" and route_for("UX-16", "missing: group", policy) == "build",
           "findings route by owner: intent to the owner, drift to a brief, citations to research, missing elements to a build")
        ok(gj[("INT-03", "project")]["status"] == "warn" and "no correction record" in gj[("INT-03", "project")]["evidence"],
           "findings with no correction record are reported")
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            cmd_correct(argparse.Namespace(project=str(jp), write=True))
        recs = load_corrections(jp / "design")
        ok(any(r["key"] == "UX-19 SCR-example" and r["route"] == "intent" for r in recs) and all(r["id"].startswith("COR-") for r in recs),
           "`correct --write` writes one routed record per finding")
        (jp / "design" / "reviews" / "INTENT-2026-12-10.yaml").write_text(
            f"bundle: {fp_i}\nreviewer: test\nverdicts:\n  - screen: SCR-example\n    verdict: serves\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            cmd_correct(argparse.Namespace(project=str(jp), write=True))
        recs = load_corrections(jp / "design")
        ok(next(r for r in recs if r["key"] == "UX-19 SCR-example")["status"] == "resolved", "a record closes when its finding is gone")
        evj = Eval(jp, policy, load_wiring(jp, policy))
        evj.run()
        ok(next(x for x in evj.results if x["check"] == "INT-03")["status"] == "pass", "with every finding routed, INT-03 passes")
    bad = json.loads(json.dumps(policy))
    bad["checks"].append(dict(bad["checks"][0]))
    ok(any("bound twice" in e for e in check_policy(bad)), "check refuses a twice-bound ID")
    late = json.loads(json.dumps(policy))
    late["enforcement"]["until"] = "2000-01-01"
    ok(blocking_now(late) and not blocking_now(policy, _dt.date(2026, 12, 10)), "warn-only window then blocking")
    print(f"{'OK' if not fails else 'FAILED'}: design-harness self-test ({len(fails)} failures)")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--self-test":
        return self_test()
    ap = argparse.ArgumentParser(prog="design-harness.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("--profile", help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    for name in ("wire", "context", "render"):
        p = sub.add_parser(name)
        p.add_argument("project")
        p.add_argument("--write", action="store_true")
    p = sub.add_parser("critic", help="write a review bundle for a fresh-context critic")
    p.add_argument("project")
    p.add_argument("--lens", default="ia")
    p.add_argument("--write", action="store_true")
    p = sub.add_parser("correct", help="route each finding to who can act on it (design/corrections.yaml)")
    p.add_argument("project")
    p.add_argument("--write", action="store_true")
    p = sub.add_parser("faults", help="break one thing at a time on a copy; show which checks notice")
    p.add_argument("project")
    p.add_argument("--only")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("confirm", help="a person confirms the intent (agents never run this)")
    p.add_argument("project")
    for name in ("census", "evaluate", "plan", "status"):
        p = sub.add_parser(name)
        p.add_argument("project")
        p.add_argument("--json", action="store_true")
        if name == "evaluate":
            p.add_argument("--write", action="store_true")
    p = sub.add_parser("run")
    p.add_argument("project")
    p.add_argument("--only", nargs="*", help="script names to run; default all mapped")
    p.add_argument("--timeout", type=int, default=1800, help="seconds per script")
    p = sub.add_parser("call")
    p.add_argument("routine")
    p.add_argument("--project", required=True)
    p.add_argument("--subject", required=True)
    p.add_argument("--from", dest="from_check", required=True)
    p.add_argument("--need")
    p.add_argument("--blocking", action="store_true")
    args = ap.parse_args(argv)
    return {"check": cmd_check, "wire": cmd_wire, "context": cmd_context, "census": cmd_census,
            "evaluate": cmd_evaluate, "plan": cmd_plan, "render": cmd_render, "run": cmd_run, "status": cmd_status, "call": cmd_call,
            "confirm": cmd_confirm, "critic": cmd_critic, "correct": cmd_correct, "faults": cmd_faults}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
