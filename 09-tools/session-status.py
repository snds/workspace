#!/usr/bin/env python3
"""Session-start ritual card — the same summary Claude Code renders.

Any surface runs this and emits the stdout as the first reply of a new session.
Stdlib-only. Read-only.

Usage:
  python3 09-tools/session-status.py
  python3 09-tools/session-status.py --surface Cursor --via cursor-hook/startup
  python3 09-tools/session-status.py --json
  python3 09-tools/session-status.py --check
  python3 09-tools/session-status.py --family claude|cursor|codex|unknown-agent|auto
  python3 09-tools/session-status.py --self-test

Family-aware (H25): when the walls family is restrictive (`unknown-agent`; `claude` was too until
2026-10-06, decision-claude-employer-surface), projects whose SESSION-STATE
`Context profile` starts with `centric-` collapse to one count line, projects with no
`personal-*` profile (missing or unrecognised) collapse to a second count line (the
fail-safe default in 00-context-profiles.md), and the pending line adds the
employer-keyword count. The full card (today's, byte for byte) is an allowlist: only
the families the surfaces.json `families` table lists, minus `unknown-agent` (today
claude, cursor, codex, gemini, copilot and human). Every other value
gets the restrictive card: `unknown-agent`, `unknown` (the resolver will not import or
detection finds no evidence), a mistyped `--family`, a surface id passed as a family,
and any family when the table cannot be read. AGENTS.md says unresolvable means the
most restrictive profile. The machine label comes from `profile_resolve.device_label()`;
if that import fails the label is the raw short hostname. Fail-open throughout.

H10: one conditional line, `- **CI:** …`, shows the latest origin/main check-run conclusion,
read ANONYMOUSLY from api.github.com (the repo is public; no credential, no token from the
environment, 3 s timeout, silent on any failure; WS_CARD_OFFLINE=1 skips the read), plus the
count of unlaned commits on origin/main (no Workspace-Lane trailer) since the lane epoch.
The line is absent when neither is known, so the card is otherwise byte-identical.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Optional

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent

AUDIT_STALE_DAYS = 14
HARNESS_MAP_STALE_DAYS = 30
AUDIT_LOG = ROOT / "06-context" / "audit-log.md"
SESSION_LOG = ROOT / "06-context" / "session-log.md"
PROJECT_CONTEXT = ROOT / "06-context" / "project-context.md"
HARNESS_STAMP = (
    ROOT / "07-projects" / "19-workspace-brain" / "reports" / "harness-map.stamp"
)
ROUTING_STAMP = (
    ROOT / "07-projects" / "19-workspace-brain" / "reports" / "skill-routing-harness.stamp"
)
SIDE_CHAT = ROOT / "06-context" / "side-chat-inbox.md"
DOCTOR_STATE = Path.home() / ".claude" / "ws-state"
# H23: the session-start sweeper's notices (09-tools/closure.py), one per dead session with
# substantive uncommitted work. Machine-local; read only.
CLOSURE_NOTICES = Path.home() / ".config" / "snds-workspace" / "telemetry" / "closure-notices.json"
UPKEEP_NOTICES = Path.home() / ".config" / "snds-workspace" / "telemetry" / "upkeep.json"  # 09-tools/upkeep.py
# H11: one conditional line when HEAD's last gate is red or did not verify (git_lanes.gate_notice reads the
# gitignored .workspace/state/last-gate.json). 1.5 s budget; a timeout says so instead of staying silent.
GATE_NOTICE_BUDGET_S = 1.5
# One conditional line in a cloud or unknown container: what the harness still needs there and who
# may fix it. The tool owns the wording; a declared device gets no line.
CLOUD_READY = ROOT / "00-bootstrap" / "cloud" / "cloud_ready.py"

EMPLOYER_PROFILE_PREFIX = "centric-"
PERSONAL_PROFILE_PREFIX = "personal-"
EMPLOYER_HANDLERS = "Claude, Cursor or Codex"
# Named families that always get the restrictive card, as profile_resolve._restricted treats them
# (tighten-only). The full card is an allowlist (full_card_families): every value the surfaces.json
# `families` table does not list, `unknown` included, gets the restrictive card too.
RESTRICTIVE_FAMILIES = ("unknown-agent",)
ORACLE_SHA = "2ff02e7"
_UNSET: Any = object()
# H10: the CI line. Constants mirror close-out-dispatch.py (TRAILER_KEY, UNLANED_SINCE; TestCloseOutDispatch
# asserts they agree).
GITHUB_API = "https://api.github.com"
CI_TIMEOUT_S = 3.0
TRAILER_KEY = "Workspace-Lane"
UNLANED_SINCE = "2026-09-26"
CI_FAILING = ("failure", "timed_out", "cancelled", "action_required", "startup_failure", "stale")
SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def _resolver() -> Any:
    """Lazy import of the vault resolver (3d import rules). None when absent. Fail-open."""
    try:
        if str(TOOLS) not in sys.path:
            sys.path.insert(0, str(TOOLS))
        import profile_resolve  # noqa: PLC0415 — lazy by contract

        return profile_resolve
    except Exception:  # fail-open: any import-time failure means "no resolver"
        return None


def _short_hostname() -> str:
    host = socket.gethostname() or "unknown-host"
    return host.split(".", 1)[0] or host


def machine_label(*, resolver: Any = _UNSET) -> str:
    pr = _resolver() if resolver is _UNSET else resolver
    if pr is not None:
        try:
            label = pr.device_label()
            if isinstance(label, str) and label.strip():
                return label
        except Exception:
            pass
    return _short_hostname()


def resolve_family(family: str = "auto", *, resolver: Any = _UNSET) -> str:
    """The walls family: explicit flag, else profile_resolve.detect_surface(). Unknown on failure."""
    if family and family != "auto":
        return family
    pr = _resolver() if resolver is _UNSET else resolver
    if pr is None:
        return "unknown"
    try:
        det = pr.detect_surface()
        fam = det.get("family_for_walls") if isinstance(det, dict) else None
        return fam if isinstance(fam, str) and fam else "unknown"
    except Exception:
        return "unknown"


def full_card_families(*, resolver: Any = _UNSET) -> frozenset:
    """Families that get the full card: the surfaces.json `families` keys minus
    RESTRICTIVE_FAMILIES. Empty when the resolver or the table is unavailable, so every family then
    gets the restrictive card (unresolvable = most restrictive)."""
    pr = _resolver() if resolver is _UNSET else resolver
    if pr is None:
        return frozenset()
    try:
        fams = pr.load_table("surfaces")["families"]
    except Exception:
        return frozenset()
    if not isinstance(fams, dict):
        return frozenset()
    return frozenset(k for k in fams if isinstance(k, str) and k and k not in RESTRICTIVE_FAMILIES)


def restrictive_family(fam: str, *, resolver: Any = _UNSET) -> bool:
    """True unless `fam` is on the full-card allowlist."""
    return fam in RESTRICTIVE_FAMILIES or fam not in full_card_families(resolver=resolver)


def employer_keywords(*, resolver: Any = _UNSET) -> Optional[list[str]]:
    """`employer_substance.count_keywords` from context-remotes, or None when unreadable."""
    pr = _resolver() if resolver is _UNSET else resolver
    if pr is None:
        return None
    try:
        table = pr.load_table("context-remotes")
        words = table["employer_substance"]["count_keywords"]
    except Exception:
        return None
    if not isinstance(words, list):
        return None
    return [w for w in words if isinstance(w, str) and w.strip()]


def count_pending_employer(keywords: list[str], path: Optional[Path] = None) -> int:
    """Open `- [ ]` lines naming any keyword (case-insensitive, word boundaries)."""
    target = path or PROJECT_CONTEXT
    if not keywords or not target.is_file():
        return 0
    rx = re.compile(
        r"(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(k) for k in keywords) + r")(?![A-Za-z0-9_])",
        re.IGNORECASE,
    )
    n = 0
    for line in target.read_text(encoding="utf-8", errors="replace").splitlines():
        if re.match(r"^\s*-\s\[\s\]\s", line) and rx.search(line):
            n += 1
    return n


def project_profile(state: Path) -> str:
    """The SESSION-STATE `Context profile` value (first token, backticks stripped)."""
    try:
        text = state.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    m = re.search(r"^\s*-\s+\*\*Context profile\*\*:\s*(.+)$", text, re.MULTILINE)
    if not m:
        return ""
    value = m.group(1).strip().lstrip("`").strip()
    return re.split(r"[`\s/]", value, maxsplit=1)[0] if value else ""


def _git(*args: str) -> str:
    try:
        r = subprocess.run(
            ["git", "-C", str(ROOT), *args],
            capture_output=True,
            text=True,
            timeout=4,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return (r.stdout or "").strip() if r.returncode == 0 else ""


def git_state() -> dict:
    branch = _git("branch", "--show-current") or "?"
    sha = _git("rev-parse", "--short", "HEAD") or "?"
    porcelain = _git("status", "--porcelain")
    dirty = len([ln for ln in porcelain.splitlines() if ln.strip()]) if porcelain else 0
    ahead = _git("rev-list", "--count", "@{u}..HEAD")
    try:
        unpushed = int(ahead) if ahead else 0
    except ValueError:
        unpushed = 0
    return {
        "branch": branch,
        "sha": sha,
        "dirty": dirty,
        "unpushed": unpushed,
        "line": (
            f"`{branch}` @ `{sha}`, "
            + ("clean" if dirty == 0 else f"{dirty} modified")
            + (f" · {unpushed} unpushed" if unpushed else "")
        ),
    }


def repo_slug(root: Optional[Path] = None) -> Optional[str]:
    """owner/repo from the origin remote (any host form), or None."""
    url = ""
    try:
        r = subprocess.run(["git", "-C", str(root or ROOT), "remote", "get-url", "origin"], capture_output=True,
                           text=True, timeout=4)
        url = (r.stdout or "").strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$", url)
    slug = f"{m.group(1)}/{m.group(2)}" if m else None
    return slug if slug and SLUG_RE.match(slug) else None


def fetch_check_runs(slug: str, *, base: str = GITHUB_API, timeout: float = CI_TIMEOUT_S,
                     opener: Any = None) -> Optional[dict]:
    """GET /repos/<slug>/commits/main/check-runs with NO credential. None on any failure."""
    if not slug or not SLUG_RE.match(slug):
        return None
    req = urllib.request.Request(
        f"{base.rstrip('/')}/repos/{slug}/commits/main/check-runs?per_page=100",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "snds-workspace-session-card"},
    )
    try:
        op = opener if opener is not None else urllib.request.build_opener()
        with op.open(req, timeout=timeout) as resp:
            data = json.loads(resp.read(2_000_000).decode("utf-8", errors="replace"))
        return data if isinstance(data, dict) else None
    except Exception:  # noqa: BLE001 - the card never fails on the network
        return None


def ci_conclusion(data: Optional[dict]) -> Optional[str]:
    runs = [r for r in (data or {}).get("check_runs") or [] if isinstance(r, dict)]
    if not runs:
        return None
    if any(r.get("status") != "completed" for r in runs):
        return "running"
    bad = sorted({str(r.get("name") or "?") for r in runs if r.get("conclusion") in CI_FAILING})
    if bad:
        more = f" +{len(bad) - 1}" if len(bad) > 1 else ""
        return f"failure ({bad[0]}{more})"
    return "success"


def unlaned_count(root: Optional[Path] = None, since: str = UNLANED_SINCE) -> Optional[int]:
    """Non-merge commits on origin/main (else HEAD) since the lane epoch with no lane trailer."""
    root = root or ROOT
    for ref in ("origin/main", "HEAD"):
        try:
            r = subprocess.run(["git", "-C", str(root), "log", ref, "--no-merges", f"--since={since}", "-n", "500",
                                f"--format=%(trailers:key={TRAILER_KEY},valueonly)%x1e"],
                               capture_output=True, text=True, timeout=4)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if r.returncode == 0:
            return sum(1 for rec in r.stdout.split("\x1e")[:-1] if not rec.strip())
    return None


def ci_line(root: Optional[Path] = None, *, base: str = GITHUB_API, opener: Any = None,
            offline: Optional[bool] = None) -> Optional[str]:
    """The card's conditional CI line, or None. The read runs in a thread capped at the timeout."""
    offline = os.environ.get("WS_CARD_OFFLINE") == "1" if offline is None else offline
    box: dict = {}
    th = None
    if not offline:
        slug = repo_slug(root)
        if slug:
            th = threading.Thread(target=lambda: box.update(v=fetch_check_runs(slug, base=base, opener=opener)),
                                  daemon=True)
            th.start()
    n = unlaned_count(root)
    if th is not None:
        th.join(CI_TIMEOUT_S + 0.2)
    concl = ci_conclusion(box.get("v"))
    parts = []
    if concl:
        parts.append(f"origin/main {concl}")
    if n:
        parts.append(f"{n} unlaned since {UNLANED_SINCE}")
    return " · ".join(parts) or None


def count_pending(path: Path | None = None) -> int:
    target = path or PROJECT_CONTEXT
    if not target.is_file():
        return 0
    text = target.read_text(encoding="utf-8", errors="replace")
    return len(re.findall(r"^\s*-\s\[\s\]\s", text, re.MULTILINE))


def last_session(path: Path | None = None) -> str:
    target = path or SESSION_LOG
    if not target.is_file():
        return ""
    in_entries = False
    in_block = False
    block_date = ""
    try:
        with target.open("r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith("## Session Entries"):
                    in_entries = True
                    continue
                if not in_entries:
                    continue
                m = re.match(r"^### (\d{4}-\d{2}-\d{2})\s+[—-]\s+(.+?)\s*$", line)
                if m:
                    return f"{m.group(1)} — {m.group(2)}"
                if line.strip() == "--- SESSION BLOCK ---":
                    in_block = True
                    block_date = ""
                    continue
                if in_block:
                    dm = re.match(r"^Date:\s*(\d{4}-\d{2}-\d{2})\s*$", line)
                    if dm:
                        block_date = dm.group(1)
                        continue
                    pm = re.match(r"^Project\(s\):\s*(.+?)\s*$", line)
                    if pm and block_date:
                        title = pm.group(1)
                        if len(title) > 100:
                            title = title[:99].rstrip() + "…"
                        return f"{block_date} — {title}"
                    if line.strip() == "--- END BLOCK ---":
                        in_block = False
    except OSError:
        return ""
    return ""


def active_projects(projects_dir: Path | None = None) -> list[tuple[str, str, str]]:
    """(folder, last-updated, title) for each 07-projects/*/SESSION-STATE.md."""
    base = projects_dir or (ROOT / "07-projects")
    if not base.is_dir():
        return []
    out: list[tuple[str, str, str]] = []
    try:
        children = sorted(base.iterdir())
    except OSError:
        return []
    for child in children:
        # A folder this process may not read (a sandbox's deny list, file permissions) is skipped:
        # on Python before 3.14, is_dir and is_file raise PermissionError instead of saying False.
        try:
            if not child.is_dir() or child.name.startswith("_"):
                continue
            state = child / "SESSION-STATE.md"
            if not state.is_file():
                continue
        except OSError:
            continue
        try:
            text = state.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        updated = ""
        m = re.search(r"_Last updated:\s*(\d{4}-\d{2}-\d{2})", text)
        if m:
            updated = m.group(1)
        title = ""
        # The history section: "## Session history", or "## History" as the history tools add it.
        after = re.split(r"^## .*[Hh]istory.*$", text, maxsplit=1, flags=re.MULTILINE)
        if len(after) == 2:
            m2 = re.search(
                r"^(?:###\s+|-\s+\*\*)\d{4}-\d{2}-\d{2}(?:\s+\d{1,2}:\d{2})?(?:\*\*)?\s+[—–-]\s+(.+?)\s*$",
                after[1],
                re.MULTILINE,
            )
            if m2:
                title = m2.group(1).strip()
                if len(title) > 100:
                    title = title[:99].rstrip() + "…"
        if not title:
            hm = re.search(
                r"^\s*-\s+\*\*Current focus(?::\*\*|\*\*:)\s*(.+)$",
                text,
                re.MULTILINE,
            )
            if hm:
                title = hm.group(1).strip()
                if len(title) > 100:
                    title = title[:99].rstrip() + "…"
        out.append((child.name, updated, title or "(no state info)"))
    return out


def doctor_misses() -> int:
    log = DOCTOR_STATE / "audit.log"
    mark_path = DOCTOR_STATE / "ack-mark"
    if not log.is_file():
        return 0
    mark = ""
    if mark_path.is_file():
        try:
            mark = mark_path.read_text(encoding="utf-8").strip()
        except OSError:
            mark = ""
    n = 0
    try:
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            if " MISS " not in line:
                continue
            ts = line.split(" ", 1)[0] if line else ""
            if not mark or ts > mark:
                n += 1
    except OSError:
        return 0
    return n


def _stamp_age_days(path: Path, key: str = "date") -> int | None:
    if not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    m = re.search(
        rf"^{key}:\s*(\d{{4}})-(\d{{2}})-(\d{{2}})\b",
        text,
        re.MULTILINE,
    )
    if not m:
        m = re.search(r"^##\s+(\d{4})-(\d{2})-(\d{2})\b", text, re.MULTILINE)
    if not m:
        return None
    try:
        last = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None
    # One clock: stamps are authored as local calendar dates, so measure against the
    # local date. Mixing a UTC "now" in made every Pacific evening read one day older.
    return (date.today() - last).days


def routing_stamp_stale(stamp: Optional[Path] = None, graph_hash: Any = None) -> Optional[str]:
    """Why the skill-routing harness stamp is stale, or None when it is current or the check cannot
    run (fail-open). The same comparison as `evaluate-skill-routing.py --stale`: the stamp's `hash:`
    against that module's graph_hash() (imported in-process, never copied; ~30 ms), then a last
    `result:` other than pass. `graph_hash` is injectable for the self-test."""
    path = ROUTING_STAMP if stamp is None else stamp
    try:
        fields: dict[str, str] = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fields[k.strip()] = v.strip()
        if graph_hash is None:
            spec = importlib.util.spec_from_file_location("ws_card_skill_routing", TOOLS / "evaluate-skill-routing.py")
            if spec is None or spec.loader is None:
                return None
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            graph_hash = mod.graph_hash
        current = str(graph_hash())
    except Exception:  # noqa: BLE001 - a card line is best effort
        return None
    if fields.get("hash") != current:
        return "routing graph changed since the last run"
    if fields.get("result") != "pass":
        return "last run did not pass"
    return None


def notices() -> list[str]:
    try:
        return _notices()
    except Exception:
        return []


def closure_notices() -> list[str]:
    try:
        obj = json.loads(CLOSURE_NOTICES.read_text(encoding="utf-8"))
        return [str(n["text"]) for n in obj.get("notices") or [] if isinstance(n, dict) and n.get("text")][:5]
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        return []


def upkeep_notices() -> list[str]:
    """The nightly upkeep timer's problems (09-tools/upkeep.py). Each run replaces the file."""
    try:
        obj = json.loads(UPKEEP_NOTICES.read_text(encoding="utf-8"))
        return [str(n["text"]) for n in obj.get("notices") or [] if isinstance(n, dict) and n.get("text")][:5]
    except (OSError, ValueError, AttributeError, KeyError, TypeError):
        return []


def gate_notices(root: Optional[Path] = None, budget: float = GATE_NOTICE_BUDGET_S) -> list[str]:
    """H11: git_lanes.gate_notice for this checkout, at most one line. Fail-open."""
    box: dict = {}
    top = root if root is not None else ROOT

    def work() -> None:
        try:
            spec = importlib.util.spec_from_file_location("ws_card_git_lanes", TOOLS / "git_lanes.py")
            if spec is None or spec.loader is None:
                return
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            box["v"] = mod.gate_notice(top)
        except Exception:  # noqa: BLE001 - a card line is best effort
            pass

    th = threading.Thread(target=work, daemon=True)
    th.start()
    th.join(budget)
    if th.is_alive():
        return ["Last-gate check skipped (budget)."]
    return [str(box["v"])] if box.get("v") else []


MCP_DRIFT = ROOT / "00-bootstrap" / "doctor" / "mcp-drift.py"


def mcp_drift_notices(script: Optional[Path] = None, budget: float = GATE_NOTICE_BUDGET_S) -> list[str]:
    """One line when a declared MCP server is missing on this device (mcp-drift.py --notice).

    Report only and fail-open: a missing script, a slow run or any error gives no line. Servers
    nobody declared stay off the card; they are in the script's full report.
    """
    path = script if script is not None else MCP_DRIFT
    if not path.is_file():
        return []
    try:
        res = subprocess.run([sys.executable, str(path), "--notice"], capture_output=True, text=True,
                             timeout=budget, check=False)
    except (OSError, subprocess.SubprocessError):
        return []
    line = res.stdout.strip().splitlines()[0] if res.returncode == 0 and res.stdout.strip() else ""
    return [line] if line else []


def cloud_notices(loader: Any = None) -> list[str]:
    """The cloud-readiness line (00-bootstrap/cloud/cloud_ready.py `notice()`), at most one. It is the
    trigger every agent sees: a cloud session with an unmet need is told the command that fixes what
    Sean pre-approved and who decides the rest. Silent on a declared device. Fail-open. `loader` is
    injectable for the self-test."""
    try:
        if loader is None:
            spec = importlib.util.spec_from_file_location("ws_card_cloud_ready", CLOUD_READY)
            if spec is None or spec.loader is None:
                return []
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            loader = mod.notice
        line = loader()
    except Exception:  # noqa: BLE001 - a card line is best effort
        return []
    return [str(line)] if line else []


BATON_LIMIT = 12 * 1024
BATON_SKIP = {".claude", ".git", "node_modules", "history", "_archive", ".smart-env"}


def baton_allowances() -> dict[str, dict]:
    """Named room past the baton limit (limit "baton-size", item = the path under 07-projects).
    Fail-open: a broken allowances file grants nothing; its own --check reports it."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from limit_allowances import for_limit
        return for_limit("baton-size")
    except Exception:  # noqa: BLE001
        return {}


def big_batons(projects_dir: Path | None = None,
               allowances: dict[str, dict] | None = None) -> list[tuple[str, int]]:
    """(path under 07-projects, bytes) for each baton over 12 KB, scoped ones too (D98).
    A baton with a named allowance may grow by what was granted (Sean, 2026-11-21: complex
    projects' batons may go over)."""
    base = projects_dir or (ROOT / "07-projects")
    if allowances is None:
        allowances = baton_allowances() if projects_dir is None else {}
    if not base.is_dir():
        return []
    out = []
    found = []
    # os.walk skips a folder it can't list (onerror ignores it); rglob can raise partway through.
    for dirpath, _dirs, files in os.walk(base, onerror=lambda _e: None):
        if "SESSION-STATE.md" in files:
            found.append(Path(dirpath) / "SESSION-STATE.md")
    for b in found:
        parts = b.relative_to(base).parts
        if any(p in BATON_SKIP for p in parts[:-1]):
            continue
        try:
            size = b.stat().st_size
        except OSError:
            continue
        name = "/".join(parts[:-1])
        room = allowances.get(name.lower(), {}).get("granted", 0)
        if size > BATON_LIMIT + room:
            out.append((name, size))
    return sorted(out, key=lambda x: -x[1])


def change_ledger_notice() -> Optional[str]:
    """Due or regressed changes, and recent mints with no row (Synapse plan 16). Reads the log and one git log;
    fail-open, so a broken ledger never blocks the card."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "change_ledger", Path(__file__).resolve().parent / "change-ledger.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.summary()
    except Exception:  # noqa: BLE001
        return None


def allowance_notice() -> Optional[str]:
    """Allowances past a limit that are due a look (graceful growth G5). Fail-open: a broken
    allowances file never blocks the card; its own --check reports that."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from limit_allowances import stale
        due = stale()
    except Exception:  # noqa: BLE001
        return None
    if not due:
        return None
    names = ", ".join(f"{r['limit']}: {r['item']}" for r in due[:3]) + (" …" if len(due) > 3 else "")
    return f"{len(due)} limit allowance(s) due a look ({names}) — python3 09-tools/limit_allowances.py"


def test_items_notice() -> Optional[str]:
    """Open test items due to clear (02-shared-references/test-items-practice.md). Reads the ledger
    only, never a tracker. Fail-open: a broken ledger never blocks the card; its --check reports it."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from test_items import due
        rows = due()
    except Exception:  # noqa: BLE001
        return None
    if not rows:
        return None
    names = ", ".join(r["what"] for r in rows[:3]) + (" …" if len(rows) > 3 else "")
    return f"{len(rows)} test item(s) due to clear ({names}) — python3 09-tools/test_items.py list --due"


def job_run_notices() -> list[str]:
    """Recurring jobs no device has run in time (09-tools/job_runs.py). Fail-open."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from job_runs import overdue_notices
        return overdue_notices()[:3]
    except Exception:  # noqa: BLE001
        return []


def test_item_setup_notice() -> Optional[str]:
    """Starts the sweep's own setup in the background when this device lacks it (12 h at most;
    never in CI or the cloud). Fail-open: see 09-tools/test_item_setup.py."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from test_item_setup import session_start_nudge
        return session_start_nudge()
    except Exception:  # noqa: BLE001
        return None


def _notices() -> list[str]:
    out: list[str] = []
    out += cloud_notices()
    out += closure_notices()
    out += upkeep_notices()
    due = allowance_notice()
    if due:
        out.append(due)
    ti = test_items_notice()
    if ti:
        out.append(ti)
    out += job_run_notices()
    setup_line = test_item_setup_notice()
    if setup_line:
        out.append(setup_line)
    big = big_batons()
    if big:
        names = ", ".join(f"{n} {s // 1024} KB" for n, s in big[:4]) + (" …" if len(big) > 4 else "")
        out.append(f"{len(big)} baton(s) over 12 KB (D98): {names} — python3 09-tools/validate-batons.py")
    misses = doctor_misses()
    if misses:
        out.append(
            f"{misses} un-acknowledged bootstrap MISS(es) — run workspace-doctor"
        )
    audit_days = _stamp_age_days(AUDIT_LOG)
    if audit_days is not None and audit_days >= AUDIT_STALE_DAYS:
        if audit_days >= AUDIT_STALE_DAYS * 2:
            out.append(
                f"P0 — workspace audit is {audit_days} days overdue "
                f"(threshold {AUDIT_STALE_DAYS}). Propose `/optimize` this session."
            )
        else:
            out.append(
                f"Workspace audit is stale — last audit {audit_days} days ago. Run `/optimize`."
            )
    harness_days = _stamp_age_days(HARNESS_STAMP)
    if harness_days is not None and harness_days >= HARNESS_MAP_STALE_DAYS:
        out.append(
            f"Harness map is stale ({harness_days} days). Run `/harness-map` when convenient."
        )
    if not ROUTING_STAMP.is_file():
        out.append(
            "Skill-routing harness stamp missing — run "
            "`python3 09-tools/evaluate-skill-routing.py` (not a blocker)."
        )
    else:
        why = routing_stamp_stale()
        if why:
            out.append(
                f"Skill-routing harness stamp is stale ({why}) — run "
                "`python3 09-tools/evaluate-skill-routing.py` (not a blocker)."
            )
    ledger = change_ledger_notice()
    if ledger:
        out.append(ledger)
    git = git_state()
    if git["unpushed"]:
        out.append(f"{git['unpushed']} unpushed commit(s) — other machines are stale until push.")
    out += gate_notices()
    out += mcp_drift_notices()
    if SIDE_CHAT.is_file():
        try:
            head = SIDE_CHAT.read_text(encoding="utf-8", errors="replace")[:400]
        except OSError:
            head = ""
        if re.search(r"^status:\s*pending\b", head, re.MULTILINE | re.IGNORECASE):
            out.append("Side-chat inbox pending — read `06-context/side-chat-inbox.md` first.")
    return out


def collect(
    surface: str = "", via: str = "session-status", family: str = "auto", *, resolver: Any = _UNSET,
    no_network: bool = False,
) -> dict:
    pr = _resolver() if resolver is _UNSET else resolver
    now = datetime.now().astimezone()
    git = git_state()
    projects = active_projects()
    fam = resolve_family(family, resolver=pr)
    hidden = 0
    undeclared = 0
    pending_employer: Optional[int] = None
    if restrictive_family(fam, resolver=pr):
        base = ROOT / "07-projects"
        profiles = {p[0]: project_profile(base / p[0] / "SESSION-STATE.md") for p in projects}
        # Fail-safe default: a project shows on a Claude card only under a declared personal profile.
        kept = [p for p in projects if profiles[p[0]].startswith(PERSONAL_PROFILE_PREFIX)]
        hidden = sum(1 for p in projects if profiles[p[0]].startswith(EMPLOYER_PROFILE_PREFIX))
        undeclared = len(projects) - len(kept) - hidden
        projects = kept
        words = employer_keywords(resolver=pr)
        if words is not None:
            pending_employer = count_pending_employer(words)
    data = {
        "branch": git["branch"],
        "sha": git["sha"],
        "date": now.strftime("%Y-%m-%d"),
        "datetime": now.strftime("%Y-%m-%d %H:%M %Z") or now.strftime("%Y-%m-%d %H:%M"),
        "via": via,
        "machine": machine_label(resolver=pr),
        "surface": surface or os.environ.get("WORKSPACE_SURFACE", "agent"),
        "last_session": last_session() or "(none in log)",
        "pending": count_pending(),
        "projects": [
            {"name": n, "updated": u, "title": t} for n, u, t in projects
        ],
        "git_line": git["line"],
        "notices": notices(),
    }
    data["family"] = fam
    data["employer_projects_hidden"] = hidden
    data["undeclared_projects_hidden"] = undeclared
    data["pending_employer"] = pending_employer
    try:
        data["ci"] = None if no_network else ci_line()
    except Exception:  # noqa: BLE001
        data["ci"] = None
    return data


def format_card(data: dict) -> str:
    lines: list[str] = []
    for note in data["notices"]:
        lines.append(f"- ⚠ {note}")
    if data["notices"]:
        lines.append("")
    lines.append(
        f"[workspace: LOADED · {data['branch']}@{data['sha']} · {data['date']} · via:{data['via']}]"
    )
    lines.append(f"**✓ Workspace loaded** — {data['machine']} · {data['datetime']}")
    lines.append("")
    lines.append(f"- **Surface:** {data['surface']}")
    lines.append(f"- **Last session:** {data['last_session']}")
    employer = data.get("pending_employer")
    split = (
        f" ({employer} employer — handled by {EMPLOYER_HANDLERS})" if employer is not None else ""
    )
    lines.append(
        f"- **Pending:** {data['pending']} items{split} → "
        "06-context/project-context.md"
    )
    hidden = data.get("employer_projects_hidden") or 0
    undeclared = data.get("undeclared_projects_hidden") or 0
    n = len(data["projects"]) + hidden + undeclared
    lines.append(f"- **Active projects ({n}):**")
    if not data["projects"] and not hidden and not undeclared:
        lines.append("  - (none with SESSION-STATE.md)")
    else:
        for p in data["projects"]:
            when = f" ({p['updated']})" if p["updated"] else ""
            lines.append(f"  - **{p['name']}**{when} — {p['title']}")
        if hidden:
            lines.append(f"  - {hidden} employer projects — handled by {EMPLOYER_HANDLERS}")
        if undeclared:
            lines.append(f"  - {undeclared} projects with no declared Context profile — hidden here until "
                         "their SESSION-STATE declares one")
    lines.append(f"- **Git:** {data['git_line']}")
    if data.get("ci"):
        lines.append(f"- **CI:** {data['ci']}")
    lines.append("")
    lines.append("What's on the agenda today?")
    return "\n".join(lines)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Session-start ritual card")
    parser.add_argument("--surface", default="")
    parser.add_argument("--via", default="session-status")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--family", default="auto",
        help="walls family: auto (profile_resolve.detect_surface), claude, cursor, codex, …; "
             "only the surfaces.json families other than unknown-agent get the full card, "
             "every other value gets the restrictive card",
    )
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    data = collect(surface=args.surface, via=args.via, family=args.family, no_network=args.check)
    if args.check:
        if not data["sha"] or data["sha"] == "?":
            print("session-status FAIL: no git sha", file=sys.stderr)
            return 1
        if data["pending"] < 0:
            print("session-status FAIL: pending count", file=sys.stderr)
            return 1
        print(
            f"OK session-status — {len(data['projects'])} projects, "
            f"{data['pending']} pending, {len(data['notices'])} notice(s)"
        )
        return 0
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print(format_card(data))
    return 0


# ---------------------------------------------------------------------------
# --self-test: the 2ff02e7 oracle plus family cases. profile_resolve is faked
# (3d parallel-wave rule); HOME-derived state points at a temp dir.
# ---------------------------------------------------------------------------

_PATH_CONSTS = (
    "ROOT", "AUDIT_LOG", "SESSION_LOG", "PROJECT_CONTEXT", "HARNESS_STAMP", "ROUTING_STAMP", "SIDE_CHAT",
)


class _FixedDateTime(datetime):
    @classmethod
    def now(cls, tz=None):  # type: ignore[override]
        return datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)


def _live_families() -> dict:
    """The live surfaces.json `families` table (test fixture input only; the card reads it through
    profile_resolve.load_table)."""
    path = TOOLS.parent / "02-shared-references" / "surfaces.json"
    return json.loads(path.read_text(encoding="utf-8"))["families"]


class _FakeResolver:
    def __init__(self, *, family: str = "claude", keywords=("acme",), label: str = "Dev A",
                 broken: bool = False, families: Any = _UNSET) -> None:
        self.family, self.keywords, self.label, self.broken = family, list(keywords), label, broken
        self.families = _live_families() if families is _UNSET else families

    def detect_surface(self, payload_hint=None, **_kw):
        if self.broken:
            raise RuntimeError("fixture: detection failed")
        return {"family_for_walls": self.family, "family": self.family, "via": "env", "verified": True}

    def device_label(self, hostname=None, **_kw):
        if self.broken:
            raise RuntimeError("fixture: no label")
        return self.label

    def load_table(self, name, **_kw):
        if self.broken or name not in ("context-remotes", "surfaces"):
            raise ValueError("fixture: no table")
        if name == "surfaces":
            if self.families is None:
                raise ValueError("fixture: no surfaces table")
            return {"families": self.families}
        return {"employer_substance": {"count_keywords": self.keywords}}


def _load_oracle(tmp: Path) -> Any:
    """The 2ff02e7 module from git history, or None when history is unavailable."""
    try:
        r = subprocess.run(
            ["git", "-C", str(ROOT), "show", f"{ORACLE_SHA}:09-tools/session-status.py"],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0 or not r.stdout:
        return None
    path = tmp / "session_status_oracle.py"
    path.write_text(r.stdout, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("session_status_oracle", path)
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@contextlib.contextmanager
def _pinned(mods: list, consts: dict, doctor: Path, label: str):
    """Point every module at the same tree, a temp doctor dir, a fixed clock and label."""
    saved = []
    for mod in mods:
        keep = {k: getattr(mod, k) for k in (*_PATH_CONSTS, "DOCTOR_STATE", "datetime", "machine_label",
                                             "active_projects")}
        if hasattr(mod, "ci_line"):
            # The CI line is network state, pinned off like the clock; its own cases run below.
            keep["ci_line"] = mod.ci_line
            mod.ci_line = lambda *a, **k: None
        if hasattr(mod, "CLOSURE_NOTICES"):
            keep["CLOSURE_NOTICES"] = mod.CLOSURE_NOTICES
            mod.CLOSURE_NOTICES = doctor / "closure-notices.json"
        if hasattr(mod, "UPKEEP_NOTICES"):
            keep["UPKEEP_NOTICES"] = mod.UPKEEP_NOTICES
            mod.UPKEEP_NOTICES = doctor / "upkeep.json"
        if hasattr(mod, "gate_notices"):
            # The H11 gate line reads machine-local gate state; its own cases run below.
            keep["gate_notices"] = mod.gate_notices
            mod.gate_notices = lambda *a, **k: []
        if hasattr(mod, "mcp_drift_notices"):
            # The MCP line reads this machine's own tool configs; the oracle predates it. Pinned
            # off here; mcp-drift.py --self-test covers the line itself.
            keep["mcp_drift_notices"] = mod.mcp_drift_notices
            mod.mcp_drift_notices = lambda *a, **k: []
        if hasattr(mod, "cloud_notices"):
            # The cloud line reads this machine (device, clone depth, installed tools); the oracle
            # predates it. Pinned off here; its own cases (injected loaders) run below.
            keep["cloud_notices"] = mod.cloud_notices
            mod.cloud_notices = lambda *a, **k: []
        if hasattr(mod, "big_batons"):
            # The baton-size line (D98) reads the live batons, which other sessions grow; the oracle
            # predates it. Pinned off here; its own cases (planted batons) run below.
            keep["big_batons"] = mod.big_batons
            mod.big_batons = lambda *a, **k: []
        if hasattr(mod, "routing_stamp_stale"):
            # The stale-stamp line hashes the live routing graph, which moves under other work; the
            # oracle predates it. Pinned off here; its own cases (planted stamps) run below.
            keep["routing_stamp_stale"] = mod.routing_stamp_stale
            mod.routing_stamp_stale = lambda *a, **k: None
        if hasattr(mod, "change_ledger_notice"):
            # The change-ledger line reads the live ledger on the real clock (so it appears whenever a
            # row comes due) and, for mints with no row, recent git history; the oracle predates it.
            # Pinned off here; change-ledger.py --self-test carries its cases.
            keep["change_ledger_notice"] = mod.change_ledger_notice
            mod.change_ledger_notice = lambda *a, **k: None
        saved.append((mod, keep))
        for k, v in consts.items():
            setattr(mod, k, v)
        mod.DOCTOR_STATE = doctor
        mod.datetime = _FixedDateTime
        mod.machine_label = lambda *a, **k: label
        # Project-line parsing (timed headings, `**Current focus:**`) evolved past the oracle on
        # purpose; share the live parser so the oracle still pins everything else byte-for-byte.
        mod.active_projects = active_projects
    try:
        yield
    finally:
        for mod, keep in saved:
            for k, v in keep.items():
                setattr(mod, k, v)


@contextlib.contextmanager
def _no_resolver_import():
    """Make `import profile_resolve` raise ImportError, then restore sys.modules."""
    saved_mod = sys.modules.get("profile_resolve", _UNSET)
    sys.modules["profile_resolve"] = None  # type: ignore[assignment]  # forces ImportError
    try:
        yield
    finally:
        if saved_mod is _UNSET:
            sys.modules.pop("profile_resolve", None)
        else:
            sys.modules["profile_resolve"] = saved_mod


def _consts_for(root: Path) -> dict:
    return {
        "ROOT": root,
        "AUDIT_LOG": root / "06-context" / "audit-log.md",
        "SESSION_LOG": root / "06-context" / "session-log.md",
        "PROJECT_CONTEXT": root / "06-context" / "project-context.md",
        "HARNESS_STAMP": root / "07-projects" / "19-workspace-brain" / "reports" / "harness-map.stamp",
        "ROUTING_STAMP": root / "07-projects" / "19-workspace-brain" / "reports"
        / "skill-routing-harness.stamp",
        "SIDE_CHAT": root / "06-context" / "side-chat-inbox.md",
    }


def _synthetic_tree(root: Path) -> None:
    """Synthetic owners only: two employer-profile projects, one personal, two with no profile line
    (one of them employer work), keyworded pending."""
    projects = {
        "01-alpha": ("personal-solo", "Alpha focus line"),
        "02-acme-work": ("centric-engineering", "ZZ-EMPLOYER-FOCUS acme widget rollout"),
        "03-beta": ("", "Beta focus line"),
        "04-acme-design": ("centric-design", "ZZ-EMPLOYER-FOCUS acme audit"),
        "05-acme-unprofiled": ("", "ZZ-EMPLOYER-FOCUS acme research with no profile line"),
    }
    for name, (profile, focus) in projects.items():
        d = root / "07-projects" / name
        d.mkdir(parents=True)
        prof = f"- **Context profile**: `{profile}` — fixture\n" if profile else ""
        d.joinpath("SESSION-STATE.md").write_text(
            f"# {name}\n\n_Last updated: 2026-01-01_\n\n{prof}- **Current focus**: {focus}\n",
            encoding="utf-8",
        )
    ctx = root / "06-context"
    ctx.mkdir(parents=True)
    ctx.joinpath("project-context.md").write_text(
        "- [ ] personal task\n"
        "- [ ] ACME review of the widget\n"
        "- [ ] acme-corp follow-up\n"
        "- [ ] acmex is not a keyword hit\n"
        "- [x] acme done item\n",
        encoding="utf-8",
    )
    ctx.joinpath("session-log.md").write_text(
        "## Session Entries\n\n### 2026-01-01 — fixture session\n", encoding="utf-8"
    )


def self_test() -> int:
    failures: list[str] = []
    passed = 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal passed
        if cond:
            passed += 1
        else:
            failures.append(f"{name}{(' — ' + detail) if detail else ''}")

    me = sys.modules[__name__]
    label = "Fixture Label"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        doctor = tmp / "home" / ".claude" / "ws-state"
        doctor.mkdir(parents=True)
        oracle = _load_oracle(tmp)
        tree = tmp / "tree"
        _synthetic_tree(tree)

        # 0. The full-card allowlist is the surfaces.json families table minus unknown-agent, read
        #    through the real resolver (Claude joined it on 2026-10-06).
        live = _live_families()
        allow = frozenset(k for k in live if k not in RESTRICTIVE_FAMILIES)
        check("allowlist is the table's families minus unknown-agent",
              full_card_families(resolver=_FakeResolver()) == allow
              and allow == {"claude", "cursor", "codex", "gemini", "copilot", "human"}, str(sorted(allow)))
        check("allowlist through the real profile_resolve.load_table",
              full_card_families() == allow, str(sorted(full_card_families())))
        check("no allowlist without the table", full_card_families(resolver=None) == frozenset()
              and full_card_families(resolver=_FakeResolver(families=None)) == frozenset()
              and full_card_families(resolver=_FakeResolver(families=["cursor"])) == frozenset())

        # 1. Oracle: every allowlisted family is byte-identical to 2ff02e7 on the same tree, by flag
        #    and by detection. Every other family is the deliberate exception (1b): restrictive card.
        oracle_skipped = oracle is None
        if oracle is None:
            print(f"  SKIP oracle — {ORACLE_SHA} not in local history (shallow clone?)")
        else:
            full_cases = [(f, _FakeResolver(family="claude")) for f in sorted(allow)]
            full_cases += [("auto", _FakeResolver(family=f)) for f in sorted(allow)]
            for label_root, root in (("real tree", ROOT), ("synthetic tree", tree)):
                with _pinned([oracle, me], _consts_for(root), doctor, label):
                    want = oracle.format_card(oracle.collect(surface="S", via="V"))
                    for fam, res in full_cases:
                        got = format_card(collect(surface="S", via="V", family=fam, resolver=res))
                        check(f"oracle {label_root} family={fam} detected={res.family}",
                              got == want, "card differs from the 2ff02e7 module")
                    restr = format_card(collect(surface="S", via="V", family="unknown-agent",
                                                resolver=_FakeResolver()))
                    ritual = [ln for ln in want.splitlines() if ln.startswith("[workspace: ")]
                    check(f"ritual line unchanged ({label_root})",
                          bool(ritual) and ritual[0] in restr.splitlines())
                    if root == tree:
                        unknown = format_card(collect(surface="S", via="V", family="auto", resolver=None))
                        check("unknown family no longer renders the 2ff02e7 full card (synthetic tree)",
                              unknown != want)

        # 1b. Any family off the allowlist → the restrictive card for the same resolver
        #     state: a failed import, a broken resolver, detection with no evidence, an agent the
        #     table cannot name, a mistyped or surface-id --family, and a named family without the table.
        for label_root, root in (("real tree", ROOT), ("synthetic tree", tree)):
            with _pinned([me], _consts_for(root), doctor, label):
                for why, fam, res, twin in (
                    ("no resolver", "auto", None, None),
                    ("broken resolver", "auto", _FakeResolver(broken=True), _FakeResolver(broken=True)),
                    ("no evidence", "auto", _FakeResolver(family="unknown"), _FakeResolver()),
                    ("empty family", "auto", _FakeResolver(family=""), _FakeResolver()),
                    ("unnamed agent", "auto", _FakeResolver(family="unknown-agent"), _FakeResolver()),
                    ("--family unknown-agent", "unknown-agent", _FakeResolver(family="cursor"), _FakeResolver()),
                    ("--family foo", "foo", _FakeResolver(family="cursor"), _FakeResolver()),
                    ("--family claude-code (a surface id)", "claude-code", _FakeResolver(family="cursor"),
                     _FakeResolver()),
                    ("detected surface id", "auto", _FakeResolver(family="cursor-cli"), _FakeResolver()),
                    ("--family codex, no resolver", "codex", None, None),
                    ("--family codex, no surfaces table", "codex", _FakeResolver(family="codex", families=None),
                     _FakeResolver()),
                ):
                    got = format_card(collect(surface="S", via="V", family=fam, resolver=res))
                    want = format_card(collect(surface="S", via="V", family="unknown-agent", resolver=twin))
                    check(f"off the allowlist ({why}, {label_root}) renders the restrictive card", got == want,
                          "card differs from the restrictive card")
        with _pinned([me], _consts_for(tree), doctor, label), _no_resolver_import():
            data = collect(surface="S", via="V", family="auto")
            card = format_card(data)
            check("import failure → restrictive card end to end",
                  data["family"] == "unknown" and data["employer_projects_hidden"] == 2
                  and data["undeclared_projects_hidden"] == 2 and "ZZ-EMPLOYER-FOCUS" not in card
                  and "  - 2 employer projects — handled by Claude, Cursor or Codex" in card.splitlines(), card)
            check("import failure → no pending split without tables",
                  "- **Pending:** 4 items → 06-context/project-context.md" in card.splitlines(), card)

        # 2. --family unknown-agent hides centric-* projects and prints the counts.
        with _pinned([me], _consts_for(tree), doctor, label):
            fake = _FakeResolver(family="unknown-agent")
            data = collect(surface="S", via="V", family="unknown-agent", resolver=fake)
            card = format_card(data)
            names = [p["name"] for p in data["projects"]]
            check("restrictive shows only personal-* projects", names == ["01-alpha"], str(names))
            check("restrictive card has no employer focus lines (an unprofiled employer project included)",
                  "ZZ-EMPLOYER-FOCUS" not in card)
            check("restrictive card count line",
                  "  - 2 employer projects — handled by Claude, Cursor or Codex" in card.splitlines(), card)
            check("restrictive card undeclared line",
                  "  - 2 projects with no declared Context profile — hidden here until their SESSION-STATE "
                  "declares one" in card.splitlines(), card)
            check("restrictive pending line",
                  "- **Pending:** 4 items (2 employer — handled by Claude, Cursor or Codex) → "
                  "06-context/project-context.md" in card.splitlines(), card)
            check("restrictive header counts all projects", "- **Active projects (5):**" in card.splitlines())
            check("json fields", data["family"] == "unknown-agent" and data["employer_projects_hidden"] == 2
                  and data["undeclared_projects_hidden"] == 2 and data["pending_employer"] == 2,
                  json.dumps({k: data[k] for k in (
                      "family", "employer_projects_hidden", "undeclared_projects_hidden", "pending_employer")}))
            auto = collect(surface="S", via="V", family="auto", resolver=fake)
            check("auto uses detect_surface family_for_walls", auto["family"] == "unknown-agent"
                  and auto["employer_projects_hidden"] == 2)
            nokw = format_card(collect(surface="S", via="V", family="unknown-agent",
                                       resolver=_FakeResolver(broken=True)))
            check("restrictive without tables still hides, no split", "ZZ-EMPLOYER-FOCUS" not in nokw
                  and "- **Pending:** 4 items → 06-context/project-context.md" in nokw.splitlines())
            cur = collect(surface="S", via="V", family="cursor", resolver=fake)
            check("cursor json fields", cur["family"] == "cursor" and cur["employer_projects_hidden"] == 0
                  and cur["undeclared_projects_hidden"] == 0 and cur["pending_employer"] is None)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                real_resolver = globals()["_resolver"]
                globals()["_resolver"] = lambda: fake
                try:
                    rc = main(["--json", "--family", "unknown-agent", "--surface", "S"])
                finally:
                    globals()["_resolver"] = real_resolver
            try:
                j = json.loads(out.getvalue())
                check("cli --json --family unknown-agent", rc == 0 and j["family"] == "unknown-agent"
                      and j["employer_projects_hidden"] == 2 and j["pending_employer"] == 2)
            except (ValueError, KeyError) as exc:
                check("cli json parses", False, repr(exc))

            def cli_card(*args: str) -> str:
                buf = io.StringIO()
                real = globals()["_resolver"]
                globals()["_resolver"] = lambda: _FakeResolver(family="cursor")
                try:
                    with contextlib.redirect_stdout(buf):
                        main(["--surface", "S", "--via", "V", *args])
                finally:
                    globals()["_resolver"] = real
                return buf.getvalue()

            restrictive = cli_card("--family", "unknown-agent")
            check("cli unknown-agent card is restrictive", "ZZ-EMPLOYER-FOCUS" not in restrictive
                  and "  - 2 employer projects — handled by Claude, Cursor or Codex" in restrictive.splitlines(), restrictive)
            for fam in ("foo", "claude-code"):
                check(f"cli --family {fam} gives the restrictive card", cli_card("--family", fam) == restrictive)
            for fam in sorted(allow):
                card = cli_card("--family", fam)
                check(f"cli --family {fam} gives the full card", card != restrictive
                      and "ZZ-EMPLOYER-FOCUS" in card and "handled by Claude, Cursor or Codex" not in card, card)

    # 3. The label: device_label when the resolver loads; raw short hostname when the import fails.
    check("label from device_label", machine_label(resolver=_FakeResolver(label="Dev B")) == "Dev B")
    check("label falls back when device_label raises",
          machine_label(resolver=_FakeResolver(broken=True)) == _short_hostname())
    with _no_resolver_import():
        check("import failure → resolver None", _resolver() is None)
        check("import failure → raw short hostname", machine_label() == socket.gethostname().split(".", 1)[0])
        check("import failure → family unknown", resolve_family("auto") == "unknown")

    # 3b. H10 CI line, offline: an injected opener stands in for api.github.com.
    class _Resp:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, _n=-1):
            return self.body

    class _Opener:
        def __init__(self, body=None, exc=None):
            self.body, self.exc, self.seen = body, exc, []

        def open(self, req, timeout=None):
            self.seen.append((req.full_url, dict(req.header_items()), timeout))
            if self.exc:
                raise self.exc
            return _Resp(self.body)

    ok_body = json.dumps({"check_runs": [{"name": "a", "status": "completed", "conclusion": "success"},
                                         {"name": "b", "status": "completed", "conclusion": "skipped"}]}).encode()
    op = _Opener(ok_body)
    got = fetch_check_runs("pat-sample/ws", base="http://stub.invalid", opener=op)
    url, headers, tmo = op.seen[0]
    check("ci read is anonymous (no Authorization header) with the 3 s timeout",
          got is not None and not any(k.lower() == "authorization" for k in headers) and tmo == CI_TIMEOUT_S
          and url.endswith("/repos/pat-sample/ws/commits/main/check-runs?per_page=100"), f"{url} {headers} {tmo}")
    check("ci conclusion success", ci_conclusion(got) == "success")
    check("ci conclusion failure names the run", ci_conclusion({"check_runs": [
        {"name": "gate-selection", "status": "completed", "conclusion": "failure"},
        {"name": "x", "status": "completed", "conclusion": "success"}]}) == "failure (gate-selection)")
    check("ci conclusion running", ci_conclusion({"check_runs": [{"name": "x", "status": "queued"}]}) == "running")
    check("ci read fails quiet", fetch_check_runs("pat-sample/ws", opener=_Opener(exc=OSError("down"))) is None
          and fetch_check_runs("bad slug/x y", opener=_Opener(ok_body)) is None and ci_conclusion(None) is None)

    # 4. No hostname→label literal remains in this module.
    src = Path(__file__).read_text(encoding="utf-8")
    check("no hostname map literal", ("HOSTNAME" + "_MAP") not in src)

    # 5. Keyword counting: word boundaries, open boxes only.
    with tempfile.TemporaryDirectory() as td:
        pc = Path(td) / "pc.md"
        pc.write_text("- [ ] Acme x\n- [ ] acmex y\n- [x] acme z\n- [ ] (acme-corp)\n", encoding="utf-8")
        check("count_pending_employer", count_pending_employer(["acme"], pc) == 2)

    # 6. active_projects: timed history headings; focus colon inside or outside the bold.
    with tempfile.TemporaryDirectory() as td:
        pd = Path(td)
        cases = {
            "a-timed": ("_Last updated: 2026-09-17_\n\n## Session history\n\n"
                        "### 2026-07-22 21:20 — checkpoint (launcher)\n", "checkpoint (launcher)"),
            "b-dated": ("## Session history\n\n### 2026-07-22 — plain title\n", "plain title"),
            "c-colon-in": ("- **Current focus:** inside colon\n", "inside colon"),
            "d-colon-out": ("- **Current focus**: outside colon\n", "outside colon"),
        }
        for name, (body, _) in cases.items():
            (pd / name).mkdir()
            (pd / name / "SESSION-STATE.md").write_text(body, encoding="utf-8")
        got = {n: (u, t) for n, u, t in active_projects(pd)}
        for name, (_, want) in cases.items():
            check(f"active_projects {name}", got.get(name, ("", ""))[1] == want, repr(got.get(name)))
        check("active_projects updated", got["a-timed"][0] == "2026-09-17")

    # 7. H11 gate line: red for HEAD → one line with the suffix; green → none; unreadable → none.
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        genv = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": td, "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_AUTHOR_NAME": "Pat", "GIT_AUTHOR_EMAIL": "pat@example.invalid",
                "GIT_COMMITTER_NAME": "Pat", "GIT_COMMITTER_EMAIL": "pat@example.invalid"}
        for args in (["init", "-q", "-b", "main"], ["commit", "-q", "--allow-empty", "-m", "base"]):
            subprocess.run(["git", "-C", str(repo), *args], env=genv, capture_output=True, timeout=30)
        tree = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD^{tree}"], env=genv, capture_output=True,
                              text=True, timeout=30).stdout.strip()
        state = repo / ".workspace" / "state"
        state.mkdir(parents=True)
        check("gate line absent without a record", gate_notices(repo, budget=10) == [])
        for status, want in (("red", True), ("green", False)):
            (state / "last-gate.json").write_text(json.dumps({"tree": tree, "gate": {
                "status": status, "detectors": ["build-registry.py"] if status == "red" else []}}), encoding="utf-8")
            got = gate_notices(repo, budget=10)
            check(f"gate line for a {status} HEAD", bool(got) == want and (not want or (
                len(got) == 1 and f"[gate:red:build-registry.py@{tree[:12]}]" in got[0])), repr(got))

    # 8. Skill-routing stamp (the retired dispatcher's `--stale` run): a planted stamp whose hash no
    #    longer matches the routing graph, or whose last run failed, fires the stale line; a current
    #    pass is silent; anything unreadable fails open; a missing stamp keeps the missing line.
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td)
        consts = _consts_for(troot)
        stamp = consts["ROUTING_STAMP"]
        stamp.parent.mkdir(parents=True)
        fixed = lambda: "feedc0de00000000"  # noqa: E731
        stale_why = "routing graph changed since the last run"
        stamp.write_text("date: 2026-01-01\nhash: 0123456789abcdef\nresult: pass\n", encoding="utf-8")
        check("routing stamp: hash drift → stale", routing_stamp_stale(stamp, fixed) == stale_why)
        stamp.write_text("date: 2026-01-01\nhash: feedc0de00000000\nresult: fail\n", encoding="utf-8")
        check("routing stamp: failed last run → stale",
              routing_stamp_stale(stamp, fixed) == "last run did not pass")
        stamp.write_text("date: 2026-01-01\nhash: feedc0de00000000\nresult: pass\n", encoding="utf-8")
        check("routing stamp: current pass → silent", routing_stamp_stale(stamp, fixed) is None)
        check("routing stamp: hash error fails open", routing_stamp_stale(stamp, lambda: 1 / 0) is None)
        check("routing stamp: missing file fails open", routing_stamp_stale(troot / "none.stamp", fixed) is None)
        stamp.write_text("date: 2026-01-01\nhash: 0000000000000000\nresult: pass\n", encoding="utf-8")
        check("routing stamp: live graph_hash import flags a planted stamp", routing_stamp_stale(stamp) == stale_why)
        doctor = troot / "home" / ".claude" / "ws-state"
        doctor.mkdir(parents=True)
        real_stale = routing_stamp_stale
        with _pinned([me], consts, doctor, label):
            globals()["routing_stamp_stale"] = lambda *a, **k: real_stale(*a, graph_hash=fixed)
            lines = _notices()
            check("routing stamp: planted stale stamp → one card notice",
                  sum("Skill-routing harness stamp is stale" in n for n in lines) == 1, repr(lines))
            stamp.write_text("date: 2026-01-01\nhash: feedc0de00000000\nresult: pass\n", encoding="utf-8")
            lines = _notices()
            check("routing stamp: current stamp → no routing notice",
                  not any("Skill-routing" in n for n in lines), repr(lines))
            stamp.unlink()
            lines = _notices()
            check("routing stamp: missing stamp → the missing line only",
                  any("Skill-routing harness stamp missing" in n for n in lines)
                  and not any("stamp is stale" in n for n in lines), repr(lines))

    # 9. Baton size line (D98): batons over 12 KB, a project's own and scoped ones deeper in it;
    #    copies in history/ or .claude/ never count; one card line names them; none over → no line.
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td)
        projects = troot / "07-projects"
        big = "x" * (BATON_LIMIT + 1)
        for rel, text in (("a/SESSION-STATE.md", big), ("a/docs/lab/SESSION-STATE.md", big),
                          ("b/SESSION-STATE.md", "small"), ("a/history/SESSION-STATE.md", big),
                          ("a/.claude/worktrees/w/SESSION-STATE.md", big)):
            f = projects / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        got = sorted(n for n, _ in big_batons(projects))
        check("baton size: project and scoped batons over 12 KB; copies skipped",
              got == ["a", "a/docs/lab"], repr(got))
        check("baton size: none over → none", big_batons(projects / "b") == [])
        got = sorted(n for n, _ in big_batons(projects, {"a": {"granted": 4096}}))
        check("baton size: an allowance gives that baton room, and only that one",
              got == ["a/docs/lab"], repr(got))
        # A project folder the process may not read (Claude Code's sandbox denying one) is skipped,
        # not a crash: before Python 3.14, Path.is_dir raises PermissionError for it.
        real_is_dir = Path.is_dir

        def blocked_is_dir(self, *a, **k):
            if self.name == "b":
                raise PermissionError(13, "Operation not permitted", str(self))
            return real_is_dir(self, *a, **k)
        Path.is_dir = blocked_is_dir
        try:
            names = [n for n, _, _ in active_projects(projects)]
        except OSError as exc:
            names = [f"raised {exc!r}"]
        finally:
            Path.is_dir = real_is_dir
        check("unreadable project folder: skipped, the rest still listed", names == ["a"], repr(names))
        doctor = troot / "home" / ".claude" / "ws-state"
        doctor.mkdir(parents=True)
        real_big = big_batons
        with _pinned([me], _consts_for(troot), doctor, label):
            globals()["big_batons"] = lambda *a, **k: real_big(projects)
            lines = _notices()
            check("baton size: one card line naming them",
                  sum("baton(s) over 12 KB" in n and "a/docs/lab" in n for n in lines) == 1, repr(lines))
            globals()["big_batons"] = lambda *a, **k: []
            check("baton size: none over → no card line", not any("over 12 KB" in n for n in _notices()))

    # 10. Cloud line: the tool's notice becomes one card line, first in the list; no notice → no line;
    #     a tool that raises or is missing never breaks the card.
    check("cloud line: the tool's notice is passed through",
          cloud_notices(lambda: "Cloud session: 1 harness need(s) unmet") == ["Cloud session: 1 harness need(s) unmet"])
    check("cloud line: no notice → no line", cloud_notices(lambda: None) == [])

    def _boom():
        raise RuntimeError("fixture: the tool failed")
    check("cloud line: a failing tool → no line", cloud_notices(_boom) == [])
    real_cloud_ready = CLOUD_READY
    try:
        globals()["CLOUD_READY"] = Path(tempfile.gettempdir()) / "ws-no-such-cloud-ready.py"
        check("cloud line: a missing tool → no line", cloud_notices() == [])
    finally:
        globals()["CLOUD_READY"] = real_cloud_ready
    check("cloud line: the live tool loads and answers", isinstance(cloud_notices(), list))
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td)
        doctor = troot / "home" / ".claude" / "ws-state"
        doctor.mkdir(parents=True)
        with _pinned([me], _consts_for(troot), doctor, label):
            globals()["cloud_notices"] = lambda *a, **k: ["Cloud session: fixture line"]
            lines = _notices()
            check("cloud line: first on the card", lines[:1] == ["Cloud session: fixture line"], repr(lines[:2]))

    for f in failures:
        print(f"  ✗ {f}", file=sys.stderr)
    if failures:
        print(f"session-status self-test FAILED — {len(failures)} of {passed + len(failures)}",
              file=sys.stderr)
        return 1
    if oracle_skipped:
        # The oracle is the byte-identity guarantee for the full (named non-Claude) cards: a run
        # without it is not green.
        print(f"SKIPPED session-status self-test — {passed} checks, the {ORACLE_SHA} oracle did not run (exit 3)")
        return 3
    print(f"OK session-status self-test — {passed} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
