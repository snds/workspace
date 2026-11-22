#!/usr/bin/env python3
"""Project doc pack checker: lint, gate, init, audit.

Standard: 02-shared-references/doc-pack-standard.md
Catalog:  02-shared-references/production-readiness.json
Templates: 00-bootstrap/templates/project-docs/

  project-docs-check.py gate  <dir> [--require G0..G4] [--ratchet] [--update-baseline] [--json]
  project-docs-check.py audit <dir>... [--map FILE] [--json]
  project-docs-check.py init  <dir> --kind K [--flags a,b] [--readiness-only] [--allow-employer]
  project-docs-check.py adopt <dir> --kind K [--flags a,b] [--from-map FILE] [--phase-pattern RE] [--allow-employer]
  project-docs-check.py items --kind K [--flags a,b]

`init` starts new work from templates. `adopt` takes on in-flight work: it maps the docs a
project already has, writes no templates, and records today's gaps as a baseline. With
`gate --ratchet`, baseline gaps are DEBT (reported, not blocking) and any new gap fails, so
new phases must meet the full standard while old debt burns down.

Exit codes: gate 0 when --require is met (or not given), 1 when not met, 2 usage/refused.
Stdlib only. Read-only except `init`, which never overwrites an existing file.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import subprocess
import sys
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
CATALOG = WS / "02-shared-references" / "production-readiness.json"
TEMPLATES = WS / "00-bootstrap" / "templates" / "project-docs"
REMOTES = WS / "02-shared-references" / "delivery-playbooks" / "context-remotes.json"

GATES = ["G0", "G1", "G2", "G3", "G4"]
GATE_NAMES = {"G0": "Intent", "G1": "Define", "G2": "Plan", "G3": "Build", "G4": "Release"}
ROLES = ["trd", "app_flow", "plan", "testing", "readiness", "decisions", "asks", "threats"]
OPTIONAL_ROLES = {"decisions", "asks", "threats"}
DEFAULT_FILES = {"trd": "TRD.md", "app_flow": "APP_FLOW.md", "plan": "IMPLEMENTATION_PLAN.md",
                 "testing": "TESTING.md", "readiness": "PRODUCTION_READINESS.md",
                 "decisions": "DECISIONS.md", "asks": "ASKS.md", "threats": "THREATS.md"}
RISKY_FLAGS = {"accounts", "ai", "data-store", "payments", "public-web", "deployed"}
# Files an un-mapped project often already has, per role (used by audit to suggest a mapping).
ALIAS_FILES = {
    "trd": ["TRD.md", "docs/TRD.md", "docs/architecture.md", "docs/plan/02-architecture.md", "ARCHITECTURE.md", "DESIGN.md", "docs/DESIGN-PLAN.md", "SPEC.md"],
    "app_flow": ["APP_FLOW.md", "docs/APP_FLOW.md", "docs/plan/03-app-experience.md", "docs/flows.md"],
    "plan": ["IMPLEMENTATION_PLAN.md", "docs/IMPLEMENTATION_PLAN.md", "docs/plan/07-roadmap.md", "ROADMAP.md", "docs/roadmap.md", "docs/INTENT.md"],
    "testing": ["TESTING.md", "docs/TESTING.md", "docs/plan/05-measurement.md", "docs/testing.md"],
    "readiness": ["PRODUCTION_READINESS.md", "docs/PRODUCTION_READINESS.md"],
    "decisions": ["DECISIONS.md", "docs/DECISIONS.md", "docs/plan/decisions.md", "docs/decisions.md", "docs/decisions"],
    "asks": ["ASKS.md", "asks.md", "docs/ASKS.md", "docs/asks.md"],
    "threats": ["THREATS.md", "docs/THREATS.md", "docs/security-review.md", "docs/threat-model.md", "SECURITY.md"],
}
SECTIONS = {
    "trd": [("overview", r"overview|summary|what (this|it) is"), ("goals", r"technical goals|goals"),
            ("stack", r"stack|technology|architecture"), ("functional", r"^functional|features|functional requirements"),
            ("non_functional", r"non[- ]functional|quality attributes|performance|security"),
            ("integrations", r"integrations?|external services|dependencies"), ("data", r"^data|data model|storage|schema"),
            ("constraints", r"constraints|limits|rules"), ("done", r"definition of done|done[- ]gate|acceptance"),
            ("open_questions", r"open questions|open decisions|unknowns")],
    "app_flow": [("entry", r"entry points?|start"), ("journey", r"primary journey|journey|main flow|user flow"),
                 ("screens", r"screens?|views|surfaces"), ("secondary", r"secondary flows?|other flows"),
                 ("states", r"states")],
    "plan": [("rule", r"project rule|rules of the road|how we build|done means|definition of done"), ("out_of_scope", r"^(out of scope|not now|non-goals|later\b)")],
    "testing": [("goal", r"(testing )?goal"), ("critical", r"critical (user )?journey|critical path|smoke"),
                ("blockers", r"release blockers?|ship blockers?|blocks release")],
}
REQUIRED = {"trd": {"overview", "goals", "stack", "functional", "non_functional", "constraints", "done", "open_questions"},
            "app_flow": {"entry", "journey", "screens", "states"},
            "plan": {"rule", "out_of_scope"}, "testing": {"goal", "critical", "blockers"}}
TEST_CATEGORIES = [("validation", r"validation|invalid|bad input"), ("errors", r"error handling|failure|offline|network"),
                   ("permissions", r"permission|access control|logged[- ]out|authori"),
                   ("devices", r"device|responsive|platform|browser"), ("a11y", r"accessib|a11y|keyboard|wcag"),
                   ("regression", r"regression")]
PHASE_RE = re.compile(r"^(#{2,4})\s+(Phase|Stage|Milestone|Wave)\s+([\w.]+)\b\s*[—–:\-]?\s*(.*)$", re.I)
HEAD_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
CHECK_RE = re.compile(r"^\s*[-*]\s+\[( |x|X|~)\]\s+(.*)$")
ID_RE = re.compile(r"^\s*[-*]\s+\[.\]\s+(\*\*)?[A-Z]{1,4}-?\d+(\.\d+)*\b|<a name=")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}")
READY_RE = re.compile(r"^\s*[-*]\s+\[( |x|X|~)\]\s+(PR-[A-Z]+-\d+)\b(.*)$")
MARKER_RE = re.compile(r"\[HUMAN[:\]]")


# ---------------------------------------------------------------- helpers
def load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def parse_frontmatter(text: str) -> dict:
    """Tiny YAML subset: scalars, [inline, lists], and one-level nested maps."""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    out: dict = {}
    cur = None
    for raw in text[3:end].splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        line = raw.split(" #", 1)[0].rstrip()
        indent = len(line) - len(line.lstrip())
        if ":" not in line:
            continue
        key, _, val = line.strip().partition(":")
        val = val.strip().strip('"').strip("'")
        if indent and cur is not None:
            out[cur][key] = val
            continue
        if val == "":
            out[key] = {}
            cur = key
        else:
            cur = None
            if val.startswith("[") and val.endswith("]"):
                out[key] = [v.strip().strip('"\'') for v in val[1:-1].split(",") if v.strip()]
            else:
                out[key] = val
    return out


def read_role(root: Path, spec: str) -> tuple[str, list[Path]]:
    """Concatenated text for a role. `spec` is one path or a comma list; a directory means its .md files.
    Every listed path must exist, or the role counts as missing."""
    files: list[Path] = []
    for part in [x.strip() for x in spec.split(",") if x.strip()]:
        p = root / part
        if p.is_dir():
            files += sorted(x for x in p.rglob("*.md") if x.is_file())
        elif p.is_file():
            files.append(p)
        else:
            return "", []
    return "\n\n".join(f.read_text(encoding="utf-8", errors="replace") for f in files), files


def headings(text: str) -> list[str]:
    out, fence = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if not fence:
            m = HEAD_RE.match(line)
            if m:
                out.append(m.group(2).strip())
    return out


def section_text(text: str, pattern: str) -> str:
    """Body under the first heading matching pattern, until a heading of same or higher level."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = HEAD_RE.match(line)
        if m and re.search(pattern, m.group(2), re.I):
            lvl = len(m.group(1))
            body = []
            for nxt in lines[i + 1:]:
                n = HEAD_RE.match(nxt)
                if n and len(n.group(1)) <= lvl:
                    break
                body.append(nxt)
            return "\n".join(body)
    return ""


def tables(text: str) -> list[dict]:
    """Markdown tables: [{heading, header:[lower], rows:[[cells]]}], outside code fences."""
    out, fence, heading = [], False, ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("```"):
            fence = not fence
        h = HEAD_RE.match(line)
        if h and not fence:
            heading = h.group(2)
        if (not fence and line.strip().startswith("|") and i + 1 < len(lines)
                and TABLE_SEP_RE.match(lines[i + 1].strip().lstrip("|"))):
            header = [c.strip().lower() for c in line.strip().strip("|").split("|")]
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append([c.strip() for c in re.split(r"(?<!\\)\|", lines[j].strip().strip("|"))])
                j += 1
            out.append({"heading": heading, "header": header, "rows": rows, "line": i})
            i = j
            continue
        i += 1
    return out


PASSED_RE = re.compile(r"\bpassed\b|✓|✅|\[x\]|\bdone\b", re.I)


def exit_test_table(text: str) -> list[dict]:
    """Rows of an '## Exit tests' table: {id, test, phase, passed}. Synapse's stage format."""
    out = []
    for t in tables(text):
        if not re.search(r"exit tests?|acceptance|verify", t["heading"], re.I):
            continue
        hdr = t["header"]
        tcol = next((k for k, c in enumerate(hdr) if re.search(r"test|check|criteri", c)), None)
        if tcol is None:
            continue
        icol = next((k for k, c in enumerate(hdr) if c in ("#", "id")), 0)
        pcol = next((k for k, c in enumerate(hdr) if re.search(r"phase|stage|milestone|wave", c)), None)
        for row in t["rows"]:
            if len(row) <= tcol:
                continue
            out.append({"id": row[icol] if icol < len(row) else "", "test": row[tcol],
                        "phase": row[pcol].strip() if pcol is not None and pcol < len(row) else "",
                        "passed": bool(PASSED_RE.search(" ".join(row)))})
    return out


def _norm(msg: str) -> str:
    return re.sub(r"\d+", "#", msg)


def _first_int(msg: str) -> int:
    m = re.search(r"\d+", msg)
    return int(m.group(0)) if m else 0


def baseline_path(root: Path) -> Path:
    for d in (root, root / "docs"):
        if (d / "DOC-PACK.md").exists():
            return d / "DOC-PACK.baseline.json"
    return root / "DOC-PACK.baseline.json"


def apply_baseline(rep: "Report", root: Path) -> dict:
    """Mark FAILs already in the baseline as DEBT. A debt whose count grew stays FAIL."""
    p = baseline_path(root)
    if not p.exists():
        return {"present": False}
    base = json.loads(p.read_text(encoding="utf-8"))
    known = {}
    for m in base.get("fails", []):
        known[_norm(m)] = max(known.get(_norm(m), 0), _first_int(m))
    debt = new = 0
    for f in rep.findings:
        if f["sev"] != "FAIL":
            continue
        k = _norm(f["msg"])
        if k in known and _first_int(f["msg"]) <= known[k]:
            f["sev"] = "DEBT"
            debt += 1
        else:
            new += 1
    current = {_norm(f["msg"]) for f in rep.findings if f["sev"] == "DEBT"}
    return {"present": True, "adopted": base.get("adopted"), "debt": debt, "new": new,
            "paid": sum(1 for k in known if k not in current), "path": str(p)}


def applies(item: dict, kind: str, flags: set) -> bool:
    a = item["applies"]
    if kind not in a.get("kinds", []):
        return False
    if not set(a.get("all", [])) <= flags:
        return False
    if a.get("any") and not (set(a["any"]) & flags):
        return False
    return True


def applicable_items(kind: str, flags: set) -> list[dict]:
    return [i for i in load_catalog()["items"] if applies(i, kind, flags)]


def owner_class(root: Path) -> str:
    try:
        url = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True,
                             text=True, timeout=5).stdout.strip()
    except Exception:
        url = ""
    if not url:
        return "local"
    m = re.search(r"(?:github\.com|bitbucket\.org)[:/]([^/]+)/", url)
    owner = m.group(1).lower() if m else ""
    try:
        table = json.loads(REMOTES.read_text(encoding="utf-8"))
        for row in table.get("owners", []):
            if row.get("owner", "").lower() == owner:
                return row.get("class", "unknown")
    except Exception:
        pass
    return "unknown"


def required_roles(kind: str, flags: set) -> set:
    req = {"plan"}
    if kind not in ("content", "research"):
        req |= {"trd", "testing"}
    if "ui" in flags:
        req.add("app_flow")
    if "deployed" in flags or kind in ("library", "plugin"):
        req.add("readiness")
    return req


# ---------------------------------------------------------------- checks
class Report:
    def __init__(self, root: Path):
        self.root = root
        self.findings: list[dict] = []  # {gate, sev, msg}
        self.facts: dict = {}

    def add(self, gate: str, sev: str, msg: str):
        self.findings.append({"gate": gate, "sev": sev, "msg": msg})

    def reached(self) -> str:
        reached = "none"
        for g in GATES:
            if any(f["gate"] == g and f["sev"] == "FAIL" for f in self.findings):
                break
            reached = g
        return reached


def check(root: Path, infer: bool = False, override: dict | None = None) -> Report:
    """override: a manifest-shaped dict (kind, flags, roles) used when the project has no DOC-PACK.md."""
    r = Report(root)
    manifest = root / "DOC-PACK.md"
    if not manifest.exists():
        alt = root / "docs" / "DOC-PACK.md"
        manifest = alt if alt.exists() else manifest
    fm = parse_frontmatter(manifest.read_text(encoding="utf-8")) if manifest.exists() else dict(override or {})
    r.facts["manifest"] = str(manifest.relative_to(root)) if manifest.exists() else None
    base = manifest.parent if manifest.exists() else root
    kind = fm.get("kind") or (guess_kind(root) if infer else "app")
    flags = set(fm["flags"]) if "flags" in fm else set(guess_flags(root) if infer else [])
    cat = load_catalog()
    if kind not in cat["kinds"]:
        r.add("G0", "FAIL", f"kind '{kind}' is not one of {cat['kinds']}")
    bad = flags - set(cat["flags"])
    if bad:
        r.add("G0", "FAIL", f"unknown flags {sorted(bad)}")
    r.facts.update(kind=kind, flags=sorted(flags), inferred=not manifest.exists(), mapped=bool(override) and not manifest.exists())
    if not manifest.exists():
        how = "audit map" if override else "guessed"
        r.add("G1", "WARN" if (infer or override) else "FAIL",
              f"no DOC-PACK.md manifest (kind/flags from {how})" if (infer or override) else "no DOC-PACK.md manifest")

    # roles -> paths
    roles_fm = fm.get("roles") if isinstance(fm.get("roles"), dict) else {}
    paths: dict = {}
    for role in ROLES:
        spec = roles_fm.get(role)
        if spec is None:
            spec = next((a for a in ALIAS_FILES[role] if (root / a).exists()), DEFAULT_FILES[role]) if infer else DEFAULT_FILES[role]
            base_for = root
        else:
            base_for = base
        paths[role] = (spec, base_for)
    r.facts["roles"] = {k: v[0] for k, v in paths.items()}
    texts: dict = {}
    req = required_roles(kind, flags)
    r.facts["adopted"] = fm.get("adopted")
    for role in ROLES:
        spec, b = paths[role]
        if role in OPTIONAL_ROLES and role not in roles_fm and not (b / spec).exists():
            texts[role] = None
            continue
        if spec.lower().startswith("n/a"):
            if role in req and "(" not in spec:
                r.add("G1", "FAIL", f"{role}: n/a needs a reason, e.g. n/a (no UI)")
            texts[role] = None
            continue
        t, files = read_role(b, spec)
        texts[role] = t if files else None
        if not files and role in req:
            gate = {"trd": "G1", "app_flow": "G1", "plan": "G2", "testing": "G3", "readiness": "G4"}[role]
            r.add(gate, "FAIL", f"{role}: missing ({spec})")
        elif not files and role in OPTIONAL_ROLES:
            r.add("G1", "WARN", f"{role}: mapped to {spec}, which does not exist")

    # G0 intent
    intent = (root / "PROJECT.md").exists() or "## Project intent" in _safe(root / "README.md") \
        or "Project intent:" in _safe(root / "AGENTS.md")
    if not intent:
        r.add("G0", "FAIL", "no project intent (PROJECT.md or README '## Project intent')")

    # sections, markers
    for role, g in (("trd", "G1"), ("app_flow", "G1"), ("plan", "G2"), ("testing", "G3")):
        t = texts.get(role)
        if not t:
            continue
        hs = headings(t)
        missing = [k for k, pat in SECTIONS[role] if k in REQUIRED[role] and not any(re.search(pat, h, re.I) for h in hs)]
        if missing:
            r.add(g, "FAIL" if not r.facts["inferred"] else "WARN", f"{role}: missing sections {missing}")
        n = len(MARKER_RE.findall(t))
        if n:
            r.add(g, "FAIL", f"{role}: {n} unfilled [HUMAN: …] markers")

    # G1 open questions
    t = texts.get("trd") or ""
    oq = section_text(t, SECTIONS["trd"][-1][1])
    for line in oq.splitlines():
        m = CHECK_RE.match(line)
        if m and m.group(1) == " " and "decide by:" not in line:
            r.add("G1", "FAIL", f"trd: open question without 'decide by:' — {m.group(2)[:70]}")
    stack = section_text(t, r"stack|technology")
    if re.search(r"\bTBD\b", stack) and not re.search(r"\bTBD\b|decide by:", oq):
        r.add("G1", "FAIL", "trd: stack has TBD with no matching open question")

    # G2/G3 phases
    plan = texts.get("plan") or ""
    pat = fm.get("phase_pattern")
    try:
        phase_re = re.compile(pat) if pat else None
    except re.error as e:
        r.add("G2", "FAIL", f"plan: phase_pattern is not a valid regex ({e})")
        phase_re = None
    phases = parse_phases(plan, phase_re)
    xtests = exit_test_table(plan)
    for p in phases:
        mine = [x for x in xtests if x["phase"] and (x["phase"] == p["id"] or x["phase"] == p["label"])]
        if mine:
            p["verify"] += len(mine)
            p["ticked"] += sum(x["passed"] for x in mine)
            p["table_tests"] = len(mine)
        if p["status"] is None and p["verify"]:
            p["status"] = ("done (derived)" if p["ticked"] == p["verify"]
                           else "active (derived)" if p["ticked"] else "planned (derived)")
    loose = [x for x in xtests if not x["phase"]]
    if loose:
        r.facts["plan_exit_tests"] = {"total": len(loose), "passed": sum(x["passed"] for x in loose)}
    r.facts["phases"] = [{"id": p["id"], "name": p["name"], "status": p["status"],
                          "verify": f"{p['ticked']}/{p['verify']}", "deps": sorted(p["deps"])} for p in phases]
    if texts.get("plan") is not None:
        if not phases:
            r.add("G2", "FAIL", "plan: no phases (## Phase N — Name)")
        oos = section_text(plan, SECTIONS["plan"][1][1])
        if texts.get("plan") and not re.search(r"^\s*[-*]\s+\S", oos, re.M):
            r.add("G2", "FAIL" if not r.facts["inferred"] else "WARN", "plan: '## Out of scope' is empty")
        for p in phases:
            for need in ("tasks", "deliverable"):
                if not p[need]:
                    r.add("G2", "FAIL", f"plan: {p['label']} has no {need}")
            if p["verify"] == 0 and p.get("verify_prose"):
                r.add("G2", "WARN", f"plan: {p['label']} exit tests are prose bullets ({p['verify_prose']}), not '- [ ] … -- measure:' checkboxes")
            elif p["verify"] == 0:
                r.add("G2", "FAIL", f"plan: {p['label']} has no Verify or Exit items")
            if p["status"] is None:
                r.add("G2", "WARN", f"plan: {p['label']} has no 'Status:' line")
            if p.get("verify_noid"):
                r.add("G2", "WARN", f"plan: {p['label']} has {p['verify_noid']} exit test(s) with no stable id (e.g. V1.2) to link to")
        status_of = {}
        for p in phases:
            status_of[p["id"].upper()] = p["status"] or "planned"
        seen_open = None
        for p in phases:
            st = p["status"] or "planned"
            if st.startswith("dropped"):
                continue
            if st.startswith(("active", "done")):
                if p["deps"] or p.get("explicit_deps"):
                    # declared or derived dependencies: only those phases matter
                    for d in sorted(p["deps"]):
                        dst = status_of.get(d.upper())
                        if dst is None:
                            continue
                        if dst.startswith("planned"):
                            r.add("G3", "FAIL", f"plan: {p['label']} is {st.split()[0]} but its dependency {d} has not started")
                        elif st.startswith("done") and not dst.startswith("done"):
                            r.add("G3", "FAIL", f"plan: {p['label']} is done but its dependency {d} is not done")
                        elif dst.startswith("active") and not p["parallel"]:
                            r.add("G3", "WARN", f"plan: {p['label']} overlaps its dependency {d}, which is still active")
                elif seen_open and not p["parallel"]:
                    r.add("G3", "FAIL", f"plan: {p['label']} is {st.split()[0]} but {seen_open} is not done")
            if not st.startswith("done") and seen_open is None:
                seen_open = p["label"]
            if st.startswith("done") and p["ticked"] < p["verify"]:
                r.add("G3", "FAIL", f"plan: {p['label']} is done with {p['verify'] - p['ticked']} unticked Verify item(s)")
        started = any((p["status"] or "").startswith(("active", "done")) for p in phases)
        r.facts["started"] = started
        if started and flags & RISKY_FLAGS and not texts.get("threats") and "threat" not in plan.lower():
            r.add("G2", "WARN", "no threat review for the active work (map a 'threats' role or add one per phase)")
        if started and kind not in ("content", "research") and not texts.get("decisions"):
            r.add("G2", "WARN", "no decision log (map a 'decisions' role: id, date, decision, why, rejected)")

    # testing categories
    tt = texts.get("testing")
    if tt:
        lacking = [k for k, pat in TEST_CATEGORIES if not re.search(pat, tt, re.I)]
        if lacking:
            r.add("G3", "WARN", f"testing: no checks for {lacking}")
        blk = section_text(tt, SECTIONS["testing"][2][1])
        open_blockers = [m.group(2) for m in (CHECK_RE.match(l) for l in blk.splitlines()) if m and m.group(1) == " "]
        r.facts["open_release_blockers"] = len(open_blockers)
        if open_blockers:
            r.add("G4", "FAIL", f"testing: {len(open_blockers)} release blocker(s) not ticked")

    # G4 readiness
    items = applicable_items(kind, flags)
    by_id = {i["id"]: i for i in items}
    rt = texts.get("readiness")
    counts = {"done": 0, "na": 0, "deferred": 0, "open": 0, "missing": 0}
    if "readiness" in req or rt:
        found = {}
        for line in (rt or "").splitlines():
            m = READY_RE.match(line)
            if m:
                found[m.group(2)] = (m.group(1), m.group(3))
        for iid, it in by_id.items():
            if iid not in found:
                counts["missing"] += 1
                continue
            box, rest = found[iid]
            if box in "xX":
                counts["done"] += 1
                if "-- evidence:" not in rest:
                    r.add("G4", "FAIL", f"readiness: {iid} ticked without '-- evidence:'")
            elif "-- n/a:" in rest:
                counts["na"] += 1
            elif "-- deferred:" in rest:
                counts["deferred"] += 1
                if it["blocker"]:
                    r.add("G4", "FAIL", f"readiness: {iid} is a blocker and cannot be deferred")
                if "-- revisit:" not in rest:
                    r.add("G4", "FAIL", f"readiness: {iid} deferred without '-- revisit:'")
            else:
                counts["open"] += 1
        if counts["missing"]:
            r.add("G4", "FAIL", f"readiness: {counts['missing']} applicable item(s) not listed (run init --readiness-only)")
        if counts["open"]:
            r.add("G4", "FAIL", f"readiness: {counts['open']} item(s) still open")
        stale = set(found) - set(by_id)
        if stale:
            r.add("G4", "WARN", f"readiness: {len(stale)} listed item(s) no longer apply to kind/flags: {sorted(stale)[:6]}")
    r.facts["readiness"] = {"applicable": len(items), **counts,
                            "blockers": sum(1 for i in items if i["blocker"])}

    # decision log shape
    dt = texts.get("decisions")
    if dt:
        hdrs = [t["header"] for t in tables(dt)]
        ok = any(any("why" in c or "reason" in c for c in h) for h in hdrs)
        alt = any(any("reject" in c or "alternative" in c for c in h) for h in hdrs)
        rows = sum(len(t["rows"]) for t in tables(dt))
        r.facts["decisions"] = rows
        if hdrs and not ok:
            r.add("G1", "WARN", "decisions: no 'why' column")
        if hdrs and not alt:
            r.add("G1", "WARN", "decisions: no 'rejected' column (record what was not chosen)")

    # asks: open questions waiting on a person
    at = texts.get("asks")
    if at is not None:
        today = _dt.date.today()
        lines = at.splitlines()
        open_asks, stale = 0, 0
        for i, line in enumerate(lines):
            m = CHECK_RE.match(line)
            if not m or m.group(1) != " ":
                continue
            open_asks += 1
            own = [line]
            for nxt in lines[i + 1:i + 6]:
                if CHECK_RE.match(nxt) or HEAD_RE.match(nxt):
                    break
                own.append(nxt)
            block = " ".join(own)
            if re.search(r"decide by:|due=|decide_by=", block):
                continue
            since = re.search(r"since=(\d{4}-\d{2}-\d{2})", block)
            if since and (today - _dt.date.fromisoformat(since.group(1))).days > 14:
                stale += 1
        r.facts["asks"] = {"open": open_asks, "stale_without_date": stale}
        if stale:
            r.add("G1", "WARN", f"asks: {stale} open ask(s) older than 14 days with no decide-by date")

    # flag sniffing
    corpus = " ".join(v for k, v in texts.items() if v and k != "readiness") + " " + _safe(root / "README.md")
    corpus = re.sub(r"<!--.*?-->", " ", corpus, flags=re.S)
    corpus = re.sub(r"\[HUMAN:[^\]]*\]", " ", corpus)
    low = corpus.lower()
    for flag, kws in cat.get("flag_keywords", {}).items():
        if flag in flags:
            continue
        hit = next((k for k in kws if k in low), None)
        if hit:
            r.add("G1", "WARN", f"docs mention '{hit.strip()}' but flag '{flag}' is off")
    return r


def _safe(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def parse_phases(text: str, phase_re: "re.Pattern | None" = None) -> list[dict]:
    """Phases from headings. Default: '## Phase|Stage|Milestone|Wave <id> — name'. A manifest
    `phase_pattern` regex (group 1 = id, optional group 2 = name) matches heading text instead,
    e.g. '^(L\\d+)\\s*·\\s*(.*)$' for Synapse's '### L0 · Model and contract'."""
    phases, cur, fence, in_table = [], None, False, None
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        if fence:
            continue
        h = HEAD_RE.match(line)
        m = PHASE_RE.match(line) if phase_re is None else None
        cm_ = phase_re.match(h.group(2)) if (phase_re is not None and h) else None
        if m or cm_:
            if m:
                pid, name, label, level = m.group(3), m.group(4).strip(), f"{m.group(2).title()} {m.group(3)}", len(m.group(1))
            else:
                pid = cm_.group(1)
                name = (cm_.group(2) if cm_.lastindex and cm_.lastindex >= 2 else "").strip()
                label, level = pid, len(h.group(1))
            cur = {"id": pid, "name": name, "label": label,
                   "level": level, "status": None, "tasks": False, "deliverable": False,
                   "verify": 0, "ticked": 0, "verify_noid": 0, "_in": None, "deps": set(),
                   "parallel": bool(re.search(r"side by side|parallel|alongside|runs with", name, re.I))}
            phases.append(cur)
            in_table = None
            continue
        if h and cur and len(h.group(1)) <= cur["level"]:
            cur = None
            continue
        if not cur:
            continue
        s = line.strip()
        # tables inside a phase: an item/task table is the task list; a test table is its exits
        if s.startswith("|"):
            if in_table is None:
                hdr = s.strip("|").lower()
                cols = [c.strip() for c in hdr.split("|")]
                cur["_depcol"] = next((k for k, c in enumerate(cols) if "depend" in c), None)
                in_table = ("tasks" if re.search(r"\bitem|\btask|\bwork", hdr)
                            else "verify" if re.search(r"test|exit|check|criteri", hdr) else "other")
                continue
            if TABLE_SEP_RE.match(s.lstrip("|").strip()):
                continue
            if in_table == "tasks":
                cur["tasks"] = cur["deliverable"] = True
                dc = cur.get("_depcol")
                cells = [c.strip() for c in s.strip("|").split("|")]
                if dc is not None and dc < len(cells):
                    for tok in re.findall(r"\b([A-Z]{1,3}\d+)\.\d+", cells[dc]):
                        if tok != cur["id"]:
                            cur["deps"].add(tok)
            elif in_table == "verify":
                cur["verify"] += 1
                cur["ticked"] += bool(PASSED_RE.search(s))
            continue
        in_table = None
        low = re.sub(r"[*_`]", "", s.lower())
        label = re.match(r"^(status|tasks?|work|deliverables?|outcome|goal|verify|verification|exit( criteria| tests?)?|acceptance)\s*:\s*(.*)$", low)
        hlabel = h and re.search(r"tasks?|deliverables?|verif|exit|acceptance", h.group(2), re.I)
        dm = re.match(r"^depends on\s*:\s*(.*)$", low)
        if dm:
            for tok in re.findall(r"(?:phase|stage|milestone|wave)?\s*([a-z]{0,3}\d+)", dm.group(1)):
                cur["deps"].add(tok.upper())
            cur["explicit_deps"] = True
            continue
        if label and label.group(1) == "status":
            if cur["status"] is None:
                cur["status"] = label.group(3).strip()
            continue
        if label or hlabel:
            key = (label.group(1) if label else hlabel.group(0)).lower()
            rest = label.group(3).strip() if label else ""
            if key.startswith(("task", "work")):
                cur["_in"] = "tasks"
            elif key.startswith(("deliverable", "outcome", "goal")):
                # a Deliverables list in a mapped plan is also its task list
                cur["_in"] = "deliverable"
                if rest and not MARKER_RE.search(rest):
                    cur["deliverable"] = True
            else:
                cur["_in"] = "verify"
                if rest:
                    cur["verify_prose"] = cur.get("verify_prose", 0) + 1
            continue
        cm = CHECK_RE.match(line)
        bullet = re.match(r"^\s*([-*]|\d+\.)\s+\S", line)
        if cm and cur["_in"] in ("verify", None, "deliverable"):
            cur["verify"] += 1
            cur["ticked"] += cm.group(1) in "xX"
            if not ID_RE.match(line):
                cur["verify_noid"] += 1
        elif cm and cur["_in"] == "tasks":
            cur["tasks"] = True
        elif bullet and not MARKER_RE.search(line):
            if cur["_in"] == "tasks":
                cur["tasks"] = True
            elif cur["_in"] == "deliverable":
                cur["deliverable"] = True
                cur["tasks"] = True
            elif cur["_in"] == "verify":
                cur["verify_prose"] = cur.get("verify_prose", 0) + 1
    for p in phases:
        p.pop("_in", None)
        p.pop("_depcol", None)
    return phases


# ---------------------------------------------------------------- inference (audit)
def guess_kind(root: Path) -> str:
    if (root / "Cargo.toml").exists() and any((root / x).exists() for x in ("src-tauri", "app", "tauri.conf.json")):
        return "app"
    pkg = _safe(root / "package.json")
    if '"workspaces"' in pkg or (root / "pnpm-workspace.yaml").exists():
        if "design system" in _safe(root / "README.md").lower():
            return "library"
    if (root / "manifest.json").exists() and "figma" in _safe(root / "manifest.json").lower():
        return "plugin"
    readme = _safe(root / "README.md").lower()
    if any(w in readme for w in ("course", "lesson", "curriculum", "module 1")):
        return "content"
    if any(w in readme for w in ("game", "three.js", "webgpu", "player")):
        return "game"
    if any(w in readme for w in ("library", "package", "tokens", "design system")):
        return "library"
    if (root / "Cargo.toml").exists() or pkg:
        return "app"
    return "research"


def guess_flags(root: Path) -> list:
    cat = load_catalog()
    text = " ".join(_safe(root / f) for f in ("README.md", "package.json", "Cargo.toml", "PROJECT.md", "AGENTS.md")).lower()
    flags = {f for f, kws in cat["flag_keywords"].items() if any(k in text for k in kws)}
    if any((root / ".github" / "workflows" / n).exists() for n in ("release.yml", "release-main.yml", "deploy.yml")):
        flags.add("deployed")
    return sorted(flags)


# ---------------------------------------------------------------- commands
def cmd_gate(a) -> int:
    root = Path(a.dir).resolve()
    rep = check(root, infer=a.infer)
    reached = rep.reached()
    rat = apply_baseline(rep, root) if (a.ratchet or a.update_baseline) else {"present": False}
    if a.update_baseline:
        if not rat["present"]:
            print("no baseline to update (run adopt first)", file=sys.stderr)
            return 2
        p = Path(rat["path"])
        base = json.loads(p.read_text(encoding="utf-8"))
        base["fails"] = [f["msg"] for f in rep.findings if f["sev"] == "DEBT"]  # never adds
        base["updated"] = _dt.date.today().isoformat()
        p.write_text(json.dumps(base, indent=1) + "\n", encoding="utf-8")
        print(f"baseline: {len(base['fails'])} debt item(s) kept, {rat['paid']} paid off")
    if a.json:
        print(json.dumps({"root": str(root), "reached": reached, "ratchet": rat, "facts": rep.facts,
                          "findings": rep.findings}, indent=1))
    else:
        print(f"{root.name}: reached {reached} ({GATE_NAMES.get(reached, 'not started')})  kind={rep.facts['kind']} flags={','.join(rep.facts['flags']) or '-'}")
        for g in GATES:
            fs = [f for f in rep.findings if f["gate"] == g]
            for f in fs:
                print(f"  {g} {f['sev']:4} {f['msg']}")
        rd = rep.facts["readiness"]
        print(f"  readiness: {rd['done']} done, {rd['na']} n/a, {rd['deferred']} deferred, {rd['open']} open, {rd['missing']} unlisted of {rd['applicable']} ({rd['blockers']} blockers)")
        for p in rep.facts.get("phases") or []:
            print(f"  phase {p['id']:8} {str(p['status'] or '-'):18} exits {p['verify']}  {p['name'][:50]}")
        if rat["present"]:
            print(f"  ratchet: {rat['new']} new FAIL(s), {rat['debt']} baseline debt, {rat['paid']} paid off since {rat['adopted']}")
    if a.ratchet:
        return 0 if rat.get("present") and rat["new"] == 0 else 1
    if a.require:
        return 0 if GATES.index(a.require) <= (GATES.index(reached) if reached in GATES else -1) else 1
    return 0


def cmd_audit(a) -> int:
    rows = []
    amap = json.loads(Path(a.map).read_text(encoding="utf-8")).get("projects", {}) if a.map else {}
    for d in a.dirs:
        root = Path(d).resolve()
        if not root.is_dir():
            continue
        entry = amap.get(root.name)
        if entry and entry.get("skip"):
            continue
        rep = check(root, infer=True, override=entry)
        rows.append({"project": root.name, "path": str(root), "owner": owner_class(root), "reached": rep.reached(),
                     "facts": rep.facts, "fails": [f for f in rep.findings if f["sev"] == "FAIL"],
                     "warns": [f for f in rep.findings if f["sev"] == "WARN"]})
    if a.json:
        print(json.dumps(rows, indent=1))
        return 0
    print("| Project | Owner | Kind (flags) | Gate | trd | app_flow | plan | testing | readiness | Fails | First blocker |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        f = r["facts"]
        req = required_roles(f["kind"], set(f["flags"]))
        cells = []
        for role in ROLES:
            spec = f["roles"][role]
            exists = bool(spec) and not spec.lower().startswith("n/a") and all(
                (Path(r["path"]) / x.strip()).exists() for x in spec.split(","))
            short = spec if len(spec) < 40 else spec[:37] + "…"
            cells.append("✓ " + short if exists else ("✗" if role in req else "—"))
        fs = sorted(r["fails"], key=lambda f: GATES.index(f["gate"]))
        first = fs[0]["gate"] + " " + fs[0]["msg"] if fs else "—"
        print(f"| {r['project']} | {r['owner']} | {f['kind']} ({','.join(f['flags']) or '-'}) | {r['reached']} | "
              + " | ".join(c.replace("|", "\\|") for c in cells) + f" | {len(r['fails'])} | {first[:90]} |")
    return 0


def readiness_doc(kind: str, flags: set, existing: str = "") -> str:
    items = applicable_items(kind, flags)
    have = set(m.group(2) for m in (READY_RE.match(l) for l in existing.splitlines()) if m)
    lines = []
    if not existing:
        lines += ["# Production readiness", "",
                  "<!-- Generated from 02-shared-references/production-readiness.json for kind="
                  f"{kind} flags={','.join(sorted(flags)) or '-'}. Mark each line [x] + '-- evidence:', "
                  "[~] + '-- n/a: reason', or leave [ ] + '-- deferred: reason -- revisit: YYYY-MM-DD'. "
                  "Blockers cannot be deferred. Regenerate after changing flags: init --readiness-only. -->", ""]
        sec = None
        for it in items:
            if it["section"] != sec:
                sec = it["section"]
                lines += ["", f"## {sec.title()}", ""]
            lines.append(f"- [ ] {it['id']} {it['title']}{' (blocker)' if it['blocker'] else ''}")
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)) + "\n"
    add = [it for it in items if it["id"] not in have]
    if not add:
        return existing
    out = existing.rstrip("\n") + f"\n\n## Added {_dt.date.today().isoformat()}\n\n"
    out += "\n".join(f"- [ ] {it['id']} {it['title']}{' (blocker)' if it['blocker'] else ''}" for it in add) + "\n"
    return out


def cmd_init(a) -> int:
    root = Path(a.dir).resolve()
    cls = owner_class(root)
    if cls in ("employer", "unknown") and not a.allow_employer:
        print(f"refused: {root} resolves to owner class '{cls}'. Employer repos get the pack by branch → PR from an "
              "employer-approved surface. Re-run with --allow-employer inside that flow.", file=sys.stderr)
        return 2
    cat = load_catalog()
    flags = set(x for x in (a.flags or "").split(",") if x)
    if a.kind not in cat["kinds"] or flags - set(cat["flags"]):
        print(f"kind must be one of {cat['kinds']}; flags from {cat['flags']}", file=sys.stderr)
        return 2
    req = required_roles(a.kind, flags)
    wrote, kept = [], []

    def put(rel: str, content: str):
        p = root / rel
        if p.exists():
            kept.append(rel)
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        wrote.append(rel)

    if not a.readiness_only:
        man = (TEMPLATES / "DOC-PACK.md").read_text(encoding="utf-8")
        man = man.replace("kind: app", f"kind: {a.kind}").replace("flags: []", f"flags: [{', '.join(sorted(flags))}]")
        for role in ROLES:
            if role not in req:
                man = man.replace(f"  {role}: {DEFAULT_FILES[role]}", f"  {role}: n/a (not required for {a.kind})")
        for role in ("trd", "app_flow", "plan", "testing"):
            if role in req:
                put(DEFAULT_FILES[role], (TEMPLATES / DEFAULT_FILES[role]).read_text(encoding="utf-8"))
        optional = ["decisions", "asks"] + (["threats"] if flags & (RISKY_FLAGS | {"desktop"}) else [])
        for role in optional:
            put(DEFAULT_FILES[role], (TEMPLATES / DEFAULT_FILES[role]).read_text(encoding="utf-8"))
        if "threats" not in optional:
            man = man.replace("  threats: THREATS.md\n", "")
        put("DOC-PACK.md", man)
    if "readiness" in req or a.readiness_only:
        p = root / DEFAULT_FILES["readiness"]
        if p.exists():
            old = p.read_text(encoding="utf-8")
            new = readiness_doc(a.kind, flags, old)
            if new != old:
                p.write_text(new, encoding="utf-8")
                wrote.append(DEFAULT_FILES["readiness"] + " (appended new items)")
            else:
                kept.append(DEFAULT_FILES["readiness"])
        else:
            put(DEFAULT_FILES["readiness"], readiness_doc(a.kind, flags))
    for w in wrote:
        print(f"wrote {w}")
    for k in kept:
        print(f"kept  {k} (exists)")
    return 0


def cmd_adopt(a) -> int:
    """In-flight work: map existing docs, write DOC-PACK.md (no templates) and a baseline."""
    root = Path(a.dir).resolve()
    cls = owner_class(root)
    if cls in ("employer", "unknown") and not a.allow_employer:
        print(f"refused: {root} resolves to owner class '{cls}'. Employer repos get the pack by branch → PR from an "
              "employer-approved surface. Re-run with --allow-employer inside that flow.", file=sys.stderr)
        return 2
    cat = load_catalog()
    flags = set(x for x in (a.flags or "").split(",") if x)
    if a.kind not in cat["kinds"] or flags - set(cat["flags"]):
        print(f"kind must be one of {cat['kinds']}; flags from {cat['flags']}", file=sys.stderr)
        return 2
    if (root / "DOC-PACK.md").exists():
        print("kept  DOC-PACK.md (exists). To re-baseline, edit it and run gate --update-baseline.")
    else:
        roles = {}
        entry = {}
        if a.from_map:
            entry = json.loads(Path(a.from_map).read_text(encoding="utf-8")).get("projects", {}).get(a.map_key or root.name, {})
            roles.update(entry.get("roles", {}))
        a.phase_pattern = a.phase_pattern or entry.get("phase_pattern")
        req = required_roles(a.kind, flags)
        for role in ROLES:
            if role in roles:
                continue
            found = next((x for x in ALIAS_FILES[role] if (root / x).exists()), None)
            if found:
                roles[role] = found
            elif role in req and role != "readiness":
                roles[role] = DEFAULT_FILES[role]  # missing; the baseline records it
            elif role not in req and role not in OPTIONAL_ROLES:
                roles[role] = f"n/a (not required for {a.kind})"
        if "readiness" in req:
            roles.setdefault("readiness", DEFAULT_FILES["readiness"])
        lines = ["---", 'doc_pack: "1.0"', f"kind: {a.kind}", f"flags: [{', '.join(sorted(flags))}]",
                 f"adopted: {_dt.date.today().isoformat()}"]
        if a.phase_pattern:
            lines.append(f'phase_pattern: "{a.phase_pattern}"')
        lines.append("roles:")
        lines += [f"  {k}: {v}" for k, v in roles.items()]
        lines += ["---", "", "# Doc pack", "",
                  "Adopted mid-flight. The roles above point at docs this project already had; nothing was",
                  "rewritten. `DOC-PACK.baseline.json` holds the gaps found on the adoption date. Run",
                  "`gate --ratchet`: old gaps report as DEBT, new gaps fail, so new phases meet the full",
                  "standard. Pay debt down, then `gate --update-baseline` (it only ever removes entries).",
                  "Standard: `02-shared-references/doc-pack-standard.md` in the workspace.", ""]
        (root / "DOC-PACK.md").write_text("\n".join(lines), encoding="utf-8")
        print("wrote DOC-PACK.md")
    if "readiness" in required_roles(a.kind, flags):
        p = root / DEFAULT_FILES["readiness"]
        rspec = parse_frontmatter((root / "DOC-PACK.md").read_text(encoding="utf-8")).get("roles", {}).get("readiness", "")
        if rspec == DEFAULT_FILES["readiness"] and not p.exists():
            p.write_text(readiness_doc(a.kind, flags), encoding="utf-8")
            print(f"wrote {DEFAULT_FILES['readiness']}")
    rep = check(root)
    bp = baseline_path(root)
    if bp.exists():
        print(f"kept  {bp.name} (exists)")
    else:
        fails = [f["msg"] for f in rep.findings if f["sev"] == "FAIL"]
        bp.write_text(json.dumps({"adopted": _dt.date.today().isoformat(), "reached": rep.reached(),
                                  "fails": fails}, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {bp.name}: {len(fails)} gap(s) recorded as debt; reached {rep.reached()}")
    return 0


def cmd_items(a) -> int:
    flags = set(x for x in (a.flags or "").split(",") if x)
    for it in applicable_items(a.kind, flags):
        print(f"{it['id']:10} {'B' if it['blocker'] else ' '} {it['section']:11} {it['title']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gate"); g.add_argument("dir"); g.add_argument("--require", choices=GATES)
    g.add_argument("--json", action="store_true"); g.add_argument("--infer", action="store_true",
                                                                  help="guess kind/flags and role files when no manifest")
    g.add_argument("--ratchet", action="store_true", help="baseline gaps are DEBT; exit 1 only on new FAILs")
    g.add_argument("--update-baseline", action="store_true", help="drop paid-off debt from the baseline (never adds)")
    ad = sub.add_parser("adopt"); ad.add_argument("dir"); ad.add_argument("--kind", required=True); ad.add_argument("--flags")
    ad.add_argument("--from-map"); ad.add_argument("--map-key", help="entry name in --from-map (default: the folder name)"); ad.add_argument("--phase-pattern"); ad.add_argument("--allow-employer", action="store_true")
    au = sub.add_parser("audit"); au.add_argument("dirs", nargs="+"); au.add_argument("--json", action="store_true")
    au.add_argument("--md", action="store_true")
    au.add_argument("--map", help="JSON {projects: {<dir name>: {kind, flags, roles, skip}}} for projects without DOC-PACK.md")
    i = sub.add_parser("init"); i.add_argument("dir"); i.add_argument("--kind", required=True); i.add_argument("--flags")
    i.add_argument("--readiness-only", action="store_true"); i.add_argument("--allow-employer", action="store_true")
    it = sub.add_parser("items"); it.add_argument("--kind", required=True); it.add_argument("--flags")
    a = ap.parse_args(argv)
    return {"gate": cmd_gate, "audit": cmd_audit, "init": cmd_init, "adopt": cmd_adopt, "items": cmd_items}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
