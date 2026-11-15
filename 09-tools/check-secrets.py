#!/usr/bin/env python3
"""Scan tracked files for well-known secret shapes. Stdlib-only.

Does not depend on gitleaks. Exit 1 on any hit. Skip _archive, lockfiles,
node_modules, *.example, and binary files.

Second class, `employer-substance` (H25; blocking against the baseline since wave 1,
W1-10): flags employer PR/issue/blob/tree URLs, file-level paths inside employer repos,
repo-level employer slugs, quoted text near those hits, and full email addresses on the
employer mail domain (`emp-email`, D-W1-5: a bare mention of the domain never counts).
The rules come from the declared tables `context-remotes.json` (`owners`,
`employer_path_globs`, `employer_substance`) and `devices.json`
(`employer_allowlist.email_domains`, exact domain, no subdomains — the same match the
identity checks use), read through `profile_resolve.load_table`. Output is
`path:line rule` only; matched text is never printed. Counts ratchet against
`02-shared-references/employer-substance-baseline.json` (may only shrink):
`--baseline-check` fails on any count above it (the workspace pre-commit lane runs it
with `--staged`; CI runs it on the full tree) and names counts below it so the
baseline gets lowered with `--write-baseline`. Sean's signed overrides (`gate_override.py`) add
to what is allowed, only when their signature verifies. On a machine with no ssh-keygen none can
verify: the check still fails, and it says an override line names those counts instead of asking
for the content to be removed. Cache-derived slug hits stay
informational (never compared with the baseline). Files that hand hits to each other by
design form one baseline pool (`BASELINE_POOLS`): session-log compaction moves blocks from
`06-context/session-log.md` into `session-log-archive.md`, so that pair is compared as one
— its combined count per rule may not exceed its combined baseline. Every other file is
compared on its own. A pool's growth line names it as `a+b`.

Usage:
  python3 09-tools/check-secrets.py
  python3 09-tools/check-secrets.py --check
  python3 09-tools/check-secrets.py --class employer-substance [--report|--baseline-check|--write-baseline]
      [--staged] [--json] [--root DIR]
  python3 09-tools/check-secrets.py --class workspace-leak [PATH ...] [--stdin] [--json] [--root DIR]
  python3 09-tools/check-secrets.py --class personal-content [--repo DIR] [--range A..B] [PATH ...] [--stdin] [--json]
  python3 09-tools/check-secrets.py --self-test

Third class, `workspace-leak` (H4): flags workspace-only content (vault paths, `^pc-` ids,
vault refs, workspace taxonomy keys such as `profile:`, context-profile names, beacon text)
in a neutral employer render or a fixture of one. Default targets: tracked `*.neutral.md`.
`intent-run init --frame` pre-scans every neutral render with it. Exit 1 on any hit.

Fourth class, `personal-content` (I3, 2026-10-23): flags personal-workspace content in what an agent
commits to an employer repo — the added lines and message of each commit in a range: vault paths,
beacon text, `vault:` refs, session markers, full addresses on a personal mail domain and URLs of
personal-owner repos block; wikilinks (Markdown only), `^pc-` ids, context-profile names and the
personal terms in devices.json `personal_markers.terms` are notices. The Claude git floor runs it at
pre-push on an employer remote. Exit 1 on a blocking hit, 2 when unreadable.

Fifth class, `machine-path` (2026-11-12, after RSI-Anything's verify_repository.py): AGENTS.md says
never hardcode a path, and nothing checked it. Flags a home-folder path with a real account name
in it (`/Users/<name>/`, `/home/<name>/`, or the Windows drive form of the same) in the shared layers. Placeholder
names (`<name>`, `you`, `runner`, `fixture`, …) never count. Out of scope by design, because they
record where things ran: `07-projects/`, `05-artifacts/`, `_archive/`, the session logs and
fragments, and the mirrored agent memory. Output is `path:line` only. Counts ratchet against
`02-shared-references/machine-path-baseline.json` (may only shrink), the same way as
employer-substance: `--baseline-check` fails on a count above it, `--write-baseline` refuses growth.

  python3 09-tools/check-secrets.py --class machine-path [--report|--baseline-check|--write-baseline]
      [--json] [--root DIR]

Exit codes (machine-path): 0 ok · 1 baseline exceeded / growth refused · 3 baseline absent.

Exit codes (employer-substance): 0 ok · 1 baseline exceeded / growth refused ·
2 usage or tables unreadable · 3 baseline absent.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any, Callable, Optional

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent

# Tight shapes only. Do not copy bootstrap-generator's generic `sk-` or
# secret-assignment patterns — they false-fire on capability-registry URLs
# and radix JSON.
PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("openai-proj-key", re.compile(r"\bsk-proj-[A-Za-z0-9_-]{20,}\b")),
)

SKIP_DIR_PARTS = frozenset({"_archive", "node_modules", ".git", "dist", "__pycache__"})
SKIP_SUFFIXES = frozenset({".example", ".lock", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".woff", ".woff2", ".ttf"})
SKIP_NAMES = frozenset({"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Cargo.lock", "poetry.lock"})
MAX_BYTES = 1_000_000


def skip_rel(rel: str) -> bool:
    path = Path(rel)
    if any(part in SKIP_DIR_PARTS for part in path.parts):
        return True
    if path.name in SKIP_NAMES:
        return True
    if path.suffix.lower() in SKIP_SUFFIXES or path.name.endswith(".example"):
        return True
    return False


def findings_in_text(text: str) -> list[tuple[str, int]]:
    """Return (pattern-name, line-number) hits. Never echo the secret."""
    hits: list[tuple[str, int]] = []
    for i, line in enumerate(text.splitlines(), 1):
        for name, rx in PATTERNS:
            if rx.search(line):
                hits.append((name, i))
    return hits


def tracked_files(root: Path | None = None) -> list[Path]:
    root = root or ROOT
    try:
        proc = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=str(root),
            capture_output=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return []
    out: list[Path] = []
    for raw in proc.stdout.split(b"\0"):
        if not raw:
            continue
        rel = raw.decode("utf-8", errors="replace")
        if skip_rel(rel):
            continue
        path = root / rel
        if not path.is_file():
            continue
        out.append(path)
    return out


def scan_file(path: Path, root: Path | None = None) -> list[str]:
    root = root or ROOT
    try:
        data = path.read_bytes()
    except OSError as e:
        return [f"{path}: unreadable ({e})"]
    if len(data) > MAX_BYTES or b"\0" in data[:8192]:
        return []
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return []
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        rel = str(path)
    return [f"{rel}:{line} {name}" for name, line in findings_in_text(text)]


def scan_root(root: Path | None = None) -> list[str]:
    root = root or ROOT
    errors: list[str] = []
    files = tracked_files(root)
    if not files:
        # Not a git checkout — still scan portable layers so tests can plant trees.
        for folder in (
            "09-tools",
            "02-shared-references",
            "03-skills",
            "08-knowledge",
            "06-context",
            "01-frameworks",
            ".github",
        ):
            base = root / folder
            if not base.is_dir():
                continue
            for path in base.rglob("*"):
                if not path.is_file():
                    continue
                rel = path.relative_to(root).as_posix()
                if skip_rel(rel):
                    continue
                errors.extend(scan_file(path, root))
        return errors
    for path in files:
        errors.extend(scan_file(path, root))
    return errors




def secrets_main() -> int:
    errors = scan_root()
    for e in errors:
        print(f"  ✗ {e}", file=sys.stderr)
    if errors:
        print(f"secret scan FAILED — {len(errors)} hit(s); do not echo values", file=sys.stderr)
        return 1
    print("OK check-secrets — no known secret shapes in tracked files")
    return 0


# ---------------------------------------------------------------------------
# employer-substance class (H25). Blocking against the baseline (W1-10); cache-derived
# slug hits stay informational.
# ---------------------------------------------------------------------------

EMP_CLASS = "employer-substance"
EMP_RULES: tuple[str, ...] = ("emp-url", "emp-path", "emp-slug", "emp-quote", "emp-email")
BASELINE_REL = "02-shared-references/employer-substance-baseline.json"
REMOTES_REL = "02-shared-references/delivery-playbooks/context-remotes.json"
EMP_EXCLUDE = frozenset({BASELINE_REL, REMOTES_REL})
# Files whose hits move between each other by design. Compaction (compact-sessions.py) moves
# old session blocks from the live log into its archive; per-file counts would rise in the
# archive although nothing was added. Each tuple is ONE pool: its combined (rule) count is
# compared with its combined baseline. Every file outside a pool stays per-file.
BASELINE_POOLS: tuple[tuple[str, ...], ...] = (
    ("06-context/session-log.md", "06-context/session-log-archive.md"),
)
QUOTE_WINDOW = 3
# Web routes that make an employer URL PR-, issue-, blob- or tree-level.
URL_KINDS = (
    "pull", "pulls", "issues", "blob", "tree", "pull-requests",
    "src", "commit", "commits", "compare", "browse",
)
_NAME = r"[A-Za-z0-9_.-]*[A-Za-z0-9][A-Za-z0-9_.-]*"
_FILE = r"[A-Za-z0-9_.@+-]*[A-Za-z0-9][A-Za-z0-9_.@+-]*"
_URL_TAIL = r"[^\s)\]>\"'`]*"
_TOKEN_RX = re.compile(r"[A-Za-z0-9_.~$@*/-]+")
# Base64 / SRI integrity blobs (lockfiles) are not paths.
_BLOB_RX = re.compile(r"^sha\d+-", re.IGNORECASE)
_GLOB_CHARS = re.compile(r"[*?\[\]]")
_ALNUM = re.compile(r"[A-Za-z0-9]")
_FENCE_RX = re.compile(r"^\s*(```|~~~)")
_QUOTE_RX = re.compile(r"^\s*>")


class EmpTableError(ValueError):
    """The declared tables could not be read or have the wrong shape."""


def _resolver() -> Any:
    """Lazy import of the vault resolver (3d import rules). None when absent."""
    try:
        if str(TOOLS) not in sys.path:
            sys.path.insert(0, str(TOOLS))
        import profile_resolve  # noqa: PLC0415 — lazy by contract

        return profile_resolve
    except (ImportError, OSError, ValueError):
        return None


class EmpRules:
    """Compiled employer-substance rules from one `context-remotes` table."""

    def __init__(self, table: dict, mail_domains: Optional[list[str]] = None) -> None:
        if not isinstance(table, dict):
            raise EmpTableError("context-remotes: not an object")
        owners = table.get("owners")
        sub = table.get("employer_substance")
        globs = table.get("employer_path_globs", [])
        if not isinstance(owners, list) or not isinstance(sub, dict):
            raise EmpTableError("context-remotes: owners/employer_substance missing")
        if not isinstance(globs, list) or not all(isinstance(g, str) for g in globs):
            raise EmpTableError("context-remotes: employer_path_globs must be a string list")
        names: list[str] = []
        for row in owners:
            if not isinstance(row, dict):
                raise EmpTableError("context-remotes: owners[] must be objects")
            if row.get("class") == "employer" and isinstance(row.get("owner"), str):
                if row["owner"].lower() not in (n.lower() for n in names):
                    names.append(row["owner"])
        lists: dict[str, list[str]] = {}
        for key in ("allow_tokens", "url_prefixes", "domains", "count_keywords"):
            val = sub.get(key, [])
            if not isinstance(val, list) or not all(isinstance(v, str) for v in val):
                raise EmpTableError(f"context-remotes: employer_substance.{key} must be a string list")
            lists[key] = [v for v in val if v]
        self.owners = names
        self.allow = {t.lower() for t in lists["allow_tokens"]}
        self.globs = [g.strip("/") for g in globs if g.strip("/")]
        kinds = "|".join(URL_KINDS)
        self.url_rx: list[re.Pattern[str]] = []
        for prefix in lists["url_prefixes"]:
            body = re.escape(prefix.rstrip("/"))
            self.url_rx.append(re.compile(
                rf"(?<![A-Za-z0-9_.-])(?:https?://)?(?:www\.)?{body}/{_NAME}/(?:{kinds})"
                rf"(?![A-Za-z0-9_-]){_URL_TAIL}",
                re.IGNORECASE,
            ))
        for dom in lists["domains"]:
            self.url_rx.append(re.compile(
                rf"(?<![A-Za-z0-9.-])(?:https?://)?(?:[A-Za-z0-9-]+\.)*{re.escape(dom)}"
                rf"(?![A-Za-z0-9-])(?!\.[A-Za-z0-9]){_URL_TAIL}",
                re.IGNORECASE,
            ))
        if names:
            alt = "|".join(re.escape(n) for n in names)
            self.path_rx: Optional[re.Pattern[str]] = re.compile(
                rf"(?<![A-Za-z0-9_.-])(?:{alt})/{_NAME}/{_FILE}", re.IGNORECASE
            )
            self.slug_rx: Optional[re.Pattern[str]] = re.compile(
                rf"(?<![A-Za-z0-9_.-])({alt})/({_NAME})", re.IGNORECASE
            )
        else:
            self.path_rx = None
            self.slug_rx = None
        # D-W1-5: a full address on the employer mail domain counts; the bare domain does not.
        # Exact domain (no subdomains), matching `profile_resolve.email_class`.
        doms = [d.strip().lstrip("@") for d in mail_domains or [] if isinstance(d, str) and d.strip()]
        self.mail_domains = doms
        self.email_rx: Optional[re.Pattern[str]] = None
        if doms:
            alt = "|".join(re.escape(d) for d in doms)
            self.email_rx = re.compile(
                rf"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@(?:{alt})(?![A-Za-z0-9-])(?!\.[A-Za-z0-9])",
                re.IGNORECASE,
            )

    # -- per-line matchers ---------------------------------------------------
    def _glob_path_spans(self, line: str) -> list[tuple[int, int]]:
        """projects_root-relative employer globs plus a file component."""
        spans: list[tuple[int, int]] = []
        if not self.globs:
            return spans
        for m in _TOKEN_RX.finditer(line):
            tok = m.group(0)
            if "/" not in tok or _BLOB_RX.match(tok):
                continue
            if m.start() and line[m.start() - 1] in "+=":
                continue
            rel = _projects_rel(tok.rstrip(".,;:"))
            if rel is None:
                continue
            for glob in self.globs:
                gsegs = glob.split("/")
                k = len(gsegs)
                if len(rel) <= k:
                    continue
                head = rel[:k]
                if any(not seg or _GLOB_CHARS.search(seg) for seg in head):
                    continue
                if not all(fnmatchcase(seg, pat) for seg, pat in zip(head, gsegs)):
                    continue
                if not _ALNUM.search(rel[k]) or _GLOB_CHARS.search(rel[k]):
                    continue
                spans.append(m.span())
                break
        return spans

    def line_hits(self, line: str) -> tuple[bool, bool, bool]:
        """(url, path, slug) for one line. URL spans mask path; path masks slug."""
        work = line
        url = False
        for rx in self.url_rx:
            for m in rx.finditer(work):
                url = True
                work = _mask(work, m.span())
        path = False
        if self.path_rx is not None:
            for m in self.path_rx.finditer(work):
                path = True
                work = _mask(work, m.span())
        for span in self._glob_path_spans(work):
            path = True
            work = _mask(work, span)
        slug = False
        if self.slug_rx is not None:
            for m in self.slug_rx.finditer(work):
                repo = m.group(2)
                if repo.lower().endswith(".git"):
                    repo = repo[:-4]
                repo = repo.rstrip(".")
                full = f"{m.group(1)}/{repo}".lower()
                if not _ALNUM.search(repo) or repo.lower() in self.allow or full in self.allow:
                    continue
                slug = True
        return url, path, slug

    def scan_text(self, text: str) -> list[tuple[int, str]]:
        """Sorted (line, rule) hits. Never returns matched text."""
        lines = text.splitlines()
        hits: set[tuple[int, str]] = set()
        anchor: list[int] = []
        quoted: list[int] = []
        in_fence = False
        for i, line in enumerate(lines, 1):
            if _FENCE_RX.match(line):
                in_fence = not in_fence
            elif in_fence or _QUOTE_RX.match(line):
                quoted.append(i)
            url, path, slug = self.line_hits(line)
            if url:
                hits.add((i, "emp-url"))
            if path:
                hits.add((i, "emp-path"))
            if slug:
                hits.add((i, "emp-slug"))
            if self.email_rx is not None and self.email_rx.search(line):
                hits.add((i, "emp-email"))
            if url or path:
                anchor.append(i)
        for q in quoted:
            if any(abs(q - a) <= QUOTE_WINDOW for a in anchor):
                hits.add((q, "emp-quote"))
        order = {r: n for n, r in enumerate(EMP_RULES)}
        return sorted(hits, key=lambda h: (h[0], order[h[1]]))


def _mask(line: str, span: tuple[int, int]) -> str:
    a, b = span
    return line[:a] + " " * (b - a) + line[b:]


def _projects_rel(tok: str) -> Optional[list[str]]:
    """Segments relative to projects_root, or None when the token is not relative to it."""
    segs = tok.split("/")
    if "Projects" in segs:
        rel = segs[segs.index("Projects") + 1:]
    elif tok.startswith(("/", "~", "$", ".")):
        return None
    else:
        rel = segs
    while rel and rel[-1] == "":
        rel.pop()
    return rel


def mail_domains(resolver: Any, root: Path) -> tuple[list[str], str]:
    """Employer mail domains from the tracked `devices` table (`employer_allowlist.email_domains`).

    Absent or unreadable: ([], reason) and the address check is a no-op with a notice."""
    try:
        dev = resolver.load_table("devices", root=root)
    except (OSError, ValueError, KeyError, TypeError):
        return [], "skipped (devices table unreadable)"
    doms = ((dev.get("employer_allowlist") or {}).get("email_domains") or []) if isinstance(dev, dict) else []
    doms = [d for d in doms if isinstance(d, str) and d.strip()] if isinstance(doms, list) else []
    return (doms, "ok") if doms else ([], "skipped (no employer mail domain declared)")


def load_emp_rules(resolver: Any, root: Path) -> EmpRules:
    rules, _status = load_emp_rules_status(resolver, root)
    return rules


def load_emp_rules_status(resolver: Any, root: Path) -> tuple[EmpRules, str]:
    if resolver is None:
        raise EmpTableError("profile_resolve unavailable")
    try:
        table = resolver.load_table("context-remotes", root=root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise EmpTableError(f"context-remotes unreadable ({type(exc).__name__})") from None
    doms, status = mail_domains(resolver, root)
    return EmpRules(table, doms), status


def _git_out(root: Path, *args: str) -> Optional[bytes]:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, timeout=30, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.stdout if proc.returncode == 0 else None


def _decode_text(data: Optional[bytes]) -> Optional[str]:
    if data is None or len(data) > MAX_BYTES or b"\0" in data[:8192]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def emp_sources(root: Path, *, staged: bool = False) -> list[tuple[str, Callable[[], Optional[bytes]]]]:
    """(rel, reader) for every scanned file: tracked (or staged) text, minus the exclusions."""
    out: list[tuple[str, Callable[[], Optional[bytes]]]] = []

    def disk(path: Path) -> Callable[[], Optional[bytes]]:
        def read() -> Optional[bytes]:
            try:
                return path.read_bytes() if path.is_file() else None
            except OSError:
                return None
        return read

    if staged:
        raw = _git_out(root, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR")
        for item in (raw or b"").split(b"\0"):
            rel = item.decode("utf-8", errors="replace")
            if rel and rel not in EMP_EXCLUDE:
                out.append((rel, (lambda r=rel: _git_out(root, "show", f":{r}"))))
        return out
    raw = _git_out(root, "ls-files", "-z")
    if raw is not None:
        for item in raw.split(b"\0"):
            rel = item.decode("utf-8", errors="replace")
            if rel and rel not in EMP_EXCLUDE:
                out.append((rel, disk(root / rel)))
        return out
    for path in sorted(root.rglob("*")):
        if ".git" in path.parts or not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel not in EMP_EXCLUDE:
            out.append((rel, disk(path)))
    return out


def emp_scan(rules: EmpRules, root: Path, *, staged: bool = False) -> dict[str, list[tuple[int, str]]]:
    found: dict[str, list[tuple[int, str]]] = {}
    for rel, read in emp_sources(root, staged=staged):
        text = _decode_text(read())
        if text is None:
            continue
        hits = rules.scan_text(text)
        if hits:
            found[rel] = hits
    return found


def emp_counts(found: dict[str, list[tuple[int, str]]]) -> tuple[dict, dict]:
    totals = {r: 0 for r in EMP_RULES}
    paths: dict[str, dict[str, int]] = {}
    for rel in sorted(found):
        per: dict[str, int] = {}
        for _line, rule in found[rel]:
            per[rule] = per.get(rule, 0) + 1
            totals[rule] += 1
        paths[rel] = {r: per[r] for r in EMP_RULES if per.get(r)}
    return totals, paths


def cache_slugs(resolver: Any, home: Optional[Path]) -> tuple[list[str], str]:
    """Employer slugs from the machine-local checkouts cache. Never compared with the baseline."""
    if resolver is None or not hasattr(resolver, "ws_paths"):
        return [], "skipped (resolver unavailable)"
    try:
        tele = Path(resolver.ws_paths(home=home)["telemetry"])
        data = json.loads((tele / "checkouts.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [], "skipped (no cache)"
    except (OSError, ValueError, KeyError, TypeError):
        return [], "skipped (cache unreadable)"
    slugs: list[str] = []
    for row in data.get("checkouts", []) if isinstance(data, dict) else []:
        if not isinstance(row, dict) or row.get("owner_class") != "employer":
            continue
        for rem in row.get("remotes", []) or []:
            slug = rem.get("slug") if isinstance(rem, dict) else None
            if isinstance(slug, str) and "/" in slug and slug.lower() not in (s.lower() for s in slugs):
                slugs.append(slug)
    return slugs, "ok"


def cache_hits(slugs: list[str], root: Path, *, staged: bool = False) -> list[tuple[str, int]]:
    if not slugs:
        return []
    rx = re.compile(
        r"(?<![A-Za-z0-9_.-])(?:" + "|".join(re.escape(s) for s in slugs) + r")(?![A-Za-z0-9_-])",
        re.IGNORECASE,
    )
    out: list[tuple[str, int]] = []
    for rel, read in emp_sources(root, staged=staged):
        text = _decode_text(read())
        if text is None:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if rx.search(line):
                out.append((rel, i))
    return out


def _load_baseline(root: Path) -> Optional[dict]:
    """None when absent; raises EmpTableError when malformed."""
    path = root / BASELINE_REL
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise EmpTableError("baseline unreadable") from None
    if (
        not isinstance(data, dict)
        or data.get("schema_version") != 1
        or not isinstance(data.get("paths"), dict)
        or not isinstance(data.get("totals"), dict)
    ):
        raise EmpTableError("baseline has the wrong shape")
    return data


def with_overrides(baseline: dict, root: Path, *, staged: bool = False) -> tuple[dict, int]:
    """The baseline plus Sean's signed overrides (gate_override.py, `gate-overrides.jsonl`), for the
    comparison only: the baseline file itself never grows. Unsigned or forged lines allow nothing; a
    missing module or ssh-keygen allows nothing. Returns (merged, number of (path, rule) allowances)."""
    try:
        extra = _gate_override().allowances(root, index=staged)
    except Exception:  # noqa: BLE001
        return baseline, 0
    if not extra:
        return baseline, 0
    return _plus_counts(baseline, extra)


def _gate_override() -> Any:
    """Lazy import of the ledger reader (3d import rules). Raises when it cannot load."""
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    import gate_override  # noqa: PLC0415

    return gate_override


def _plus_counts(baseline: dict, extra: dict) -> tuple[dict, int]:
    """A copy of `baseline` with `extra` ({path: {rule: count}}) added. Returns (merged, pairs added)."""
    merged = dict(baseline)
    merged["paths"] = {k: dict(v) if isinstance(v, dict) else v for k, v in (baseline.get("paths") or {}).items()}
    n = 0
    for rel, per in extra.items():
        tgt = merged["paths"].setdefault(rel, {})
        for rule, c in per.items():
            tgt[rule] = (tgt.get(rule, 0) if isinstance(tgt.get(rule), int) else 0) + c
            n += 1
    return merged, n


def unverified_growth(grew: list[tuple[str, str, int, int]], compare: dict, baseline: dict, root: Path, *,
                      staged: bool = False, only: Optional[set] = None) -> set[tuple[str, str]]:
    """The (path, rule) pairs in `grew` that a ledger line names but this machine cannot verify,
    because ssh-keygen is missing. Wording only: every pair stays in `grew` and the check still fails.
    A pair is named when the unverified counts, added to what is allowed, would cover it. Without
    this, a machine with no OpenSSH tells the reader to remove content Sean signed an override for.
    Empty on any error, and always empty when ssh-keygen is present."""
    if not grew:
        return set()
    try:
        pending = _gate_override().unverifiable(root, index=staged)
        if not pending:
            return set()
        would, _added = _plus_counts(baseline, pending)
        still = {(p, r) for p, r, _now, _cap in baseline_growth(compare, would, only=only)}
    except Exception:  # noqa: BLE001 — wording must never break the gate
        return set()
    return {(p, r) for p, r, _now, _cap in grew} - still


def pool_label(pool: tuple[str, ...]) -> str:
    """How a baseline pool is named in growth lines and the JSON envelope."""
    return "+".join(pool)


def _cap(base: dict, rel: str, rule: str) -> int:
    allowed = base.get(rel)
    cap = allowed.get(rule, 0) if isinstance(allowed, dict) else 0
    return cap if isinstance(cap, int) else 0


def _pool_sum(counts: dict, pool: tuple[str, ...], rule: str) -> int:
    return sum(counts.get(rel, {}).get(rule, 0) if isinstance(counts.get(rel), dict) else 0 for rel in pool)


def baseline_shrink(paths: dict, baseline: dict, *,
                    pools: tuple[tuple[str, ...], ...] = BASELINE_POOLS) -> int:
    """How many baseline (path, rule) counts the tree now sits below (full-tree scans only).
    A pool counts once per rule, when its combined count sits below its combined baseline."""
    base = baseline.get("paths") or {}
    pooled = {rel for pool in pools for rel in pool}
    n = 0
    for rel, allowed in base.items():
        if rel in pooled or not isinstance(allowed, dict):
            continue
        for rule, cap in allowed.items():
            if isinstance(cap, int) and paths.get(rel, {}).get(rule, 0) < cap:
                n += 1
    for pool in pools:
        for rule in EMP_RULES:
            if _pool_sum(paths, pool, rule) < _pool_sum(base, pool, rule):
                n += 1
    return n


def baseline_growth(paths: dict, baseline: dict, *, only: Optional[set] = None,
                    pools: tuple[tuple[str, ...], ...] = BASELINE_POOLS) -> list[tuple[str, str, int, int]]:
    """(path, rule, now, allowed) for every count above the baseline or new. A pool is compared
    whole — (pool_label, rule, combined now, combined allowed) — when `only` is None or names
    any of its members."""
    base = baseline.get("paths", {})
    pooled = {rel for pool in pools for rel in pool}
    grew: list[tuple[str, str, int, int]] = []
    for rel in sorted(paths):
        if rel in pooled or (only is not None and rel not in only):
            continue
        for rule, n in paths[rel].items():
            cap = _cap(base, rel, rule)
            if n > cap:
                grew.append((rel, rule, n, cap))
    for pool in pools:
        if only is not None and not (set(pool) & only):
            continue
        for rule in EMP_RULES:
            n, cap = _pool_sum(paths, pool, rule), _pool_sum(base, pool, rule)
            if n > cap:
                grew.append((pool_label(pool), rule, n, cap))
    return grew


def pool_counts_from_index(rules: "EmpRules", root: Path, paths: dict, only: set,
                           pools: tuple[tuple[str, ...], ...] = BASELINE_POOLS) -> dict:
    """A staged scan sees only staged files. A pool the staged set touches is compared whole, so
    each member missing from `paths` is counted from the index (`git show :rel`) — the state the
    commit would land. Returns a new paths dict; the findings list is not changed."""
    out = dict(paths)
    for pool in pools:
        if not (set(pool) & only):
            continue
        for rel in pool:
            if rel in out:
                continue
            text = _decode_text(_git_out(root, "show", f":{rel}"))
            if text is None:
                continue
            per: dict[str, int] = {}
            for _line, rule in rules.scan_text(text):
                per[rule] = per.get(rule, 0) + 1
            if per:
                out[rel] = {r: per[r] for r in EMP_RULES if per.get(r)}
    return out


def _head_sha(root: Path) -> str:
    out = _git_out(root, "rev-parse", "HEAD")
    return out.decode().strip() if out else "unknown"


def _dump(obj: dict) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def run_employer(
    args: argparse.Namespace, *, resolver: Any = None, home: Optional[Path] = None
) -> int:
    root = Path(args.root).resolve() if args.root else ROOT
    mode = "write-baseline" if args.write_baseline else "baseline-check" if args.baseline_check else "report"
    env: dict[str, Any] = {"schema_version": 1, "cmd": EMP_CLASS, "mode": mode, "staged": bool(args.staged)}

    def finish(rc: int) -> int:
        env["exit"] = rc
        if args.json:
            print(json.dumps(env, indent=2, ensure_ascii=False))
        return rc

    if args.staged and args.write_baseline:
        print("employer-substance: --write-baseline needs the full tree, not --staged", file=sys.stderr)
        return finish(2)
    try:
        rules, mail_status = load_emp_rules_status(resolver, root)
    except EmpTableError as exc:
        print(f"employer-substance: tables unreadable — {exc}", file=sys.stderr)
        env["error"] = str(exc)
        return finish(2)
    found = emp_scan(rules, root, staged=args.staged)
    totals, paths = emp_counts(found)
    slugs, cache_status = cache_slugs(resolver, home)
    chits = cache_hits(slugs, root, staged=args.staged)
    env["totals"] = totals
    env["email_domains"] = {"status": mail_status, "count": len(rules.mail_domains)}
    env["findings"] = [
        {"path": rel, "line": line, "rule": rule} for rel in sorted(found) for line, rule in found[rel]
    ]
    env["cache_derived"] = {
        "status": cache_status,
        "hits": [{"path": rel, "line": line} for rel, line in chits],
        "compared_with_baseline": False,
    }
    human = not args.json
    if human:
        for item in env["findings"]:
            print(f"{item['path']}:{item['line']} {item['rule']}")
        for rel, line in chits:
            print(f"cache-derived: {rel}:{line} emp-slug")
        if not chits:
            print(f"cache-derived: {len(chits)} hit(s) — {cache_status}")
        if mail_status != "ok":
            print(f"emp-email: {mail_status}; the address check did not run")
        summary = " · ".join(f"{r} {totals[r]}" for r in EMP_RULES)
        print(f"employer-substance ({mode}): {summary} in {len(paths)} file(s)")

    if mode == "report":
        return finish(0)

    try:
        baseline = _load_baseline(root)
    except EmpTableError as exc:
        print(f"employer-substance: {exc}", file=sys.stderr)
        env["error"] = str(exc)
        return finish(2)

    if mode == "baseline-check":
        if baseline is None:
            print(f"employer-substance: baseline absent ({BASELINE_REL})", file=sys.stderr)
            env["error"] = "baseline absent"
            return finish(3)
        only = set(found) if args.staged else None
        compare = pool_counts_from_index(rules, root, paths, only) if only is not None else paths
        baseline, granted = with_overrides(baseline, root, staged=args.staged)
        env["overrides"] = granted
        grew = baseline_growth(compare, baseline, only=only)
        # Pairs an override line names but this machine cannot verify (no ssh-keygen). They still fail.
        held = unverified_growth(grew, compare, baseline, root, staged=args.staged, only=only)
        env["unverified_overrides"] = len(held)
        env["growth"] = [
            {"path": p, "rule": r, "count": n, "baseline": c, **({"override": "unverified"} if (p, r) in held else {})}
            for p, r, n, c in grew
        ]
        for p, r, n, c in grew:
            note = " (an override line names this; not verified here)" if (p, r) in held else ""
            print(f"  ✗ {p} {r} {n} > baseline {c}{note}", file=sys.stderr)
        if grew:
            if len(grew) > len(held):
                print(f"employer-substance baseline EXCEEDED — {len(grew) - len(held)} (path, rule) count(s). "
                      f"Remove the employer content; the baseline never grows", file=sys.stderr)
            if held:
                print(f"employer-substance: {len(held)} (path, rule) count(s) are named by an override line in "
                      f"{_gate_override().LEDGER_REL} whose signature this machine cannot check (ssh-keygen not found). "
                      f"They still count, so the check fails. Install OpenSSH and run it again before "
                      f"removing anything", file=sys.stderr)
            return finish(1)
        shrink = 0 if args.staged else baseline_shrink(paths, baseline)
        env["below_baseline"] = shrink
        if human:
            print("OK employer-substance — no (path, rule) count above the baseline")
            if shrink:
                print(f"employer-substance: {shrink} (path, rule) count(s) below the baseline; lower it: "
                      f"python3 09-tools/check-secrets.py --class {EMP_CLASS} --write-baseline")
        return finish(0)

    # write-baseline. Counts an override allows stay in the ledger, never folded into the baseline.
    _merged, granted = with_overrides({"paths": {}}, root)
    if granted:
        for rel, per in _merged["paths"].items():
            cur = paths.get(rel)
            if not isinstance(cur, dict):
                continue
            for rule, c in per.items():
                left = cur.get(rule, 0) - c
                if left > 0:
                    cur[rule] = left
                else:
                    cur.pop(rule, None)
            if not cur:
                paths.pop(rel)
        totals = {r: sum(per.get(r, 0) for per in paths.values()) for r in EMP_RULES}
    if baseline is not None:
        grew = baseline_growth(paths, baseline)
        env["growth"] = [{"path": p, "rule": r, "count": n, "baseline": c} for p, r, n, c in grew]
        if grew:
            for p, r, n, c in grew:
                print(f"  ✗ {p} {r} {n} > baseline {c}", file=sys.stderr)
            print("employer-substance: refusing to rewrite a baseline that would grow", file=sys.stderr)
            return finish(1)
    record = {
        "schema_version": 1,
        "generated_at": date.today().isoformat(),
        "generated_from": _head_sha(root),
        "rules": list(EMP_RULES),
        "totals": totals,
        "paths": paths,
    }
    target = root / BASELINE_REL
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_dump(record), encoding="utf-8")
    except OSError as exc:
        print(f"employer-substance: cannot write baseline ({type(exc).__name__})", file=sys.stderr)
        return finish(2)
    env["written"] = BASELINE_REL
    if human:
        print(f"wrote {BASELINE_REL}")
    return finish(0)


# ---------------------------------------------------------------------------
# Third class: workspace-leak (H4). Workspace-only content in a neutral employer render.
# ---------------------------------------------------------------------------

WS_LEAK_CLASS = "workspace-leak"
WS_VAULT_DIRS = ("00-bootstrap", "01-frameworks", "02-shared-references", "03-skills", "04-preferences",
                 "05-artifacts", "06-context", "07-projects", "08-knowledge", "09-tools", "_archive")
WS_LEAK_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ws-vault-path", re.compile(r"(?<![\w.-])(?:" + "|".join(re.escape(d) for d in WS_VAULT_DIRS) + r")/")),
    ("ws-vault-ref", re.compile(r"\bvault:[A-Za-z0-9_.-]+|\[\[[^\]\n]+\]\]")),
    ("ws-pc-id", re.compile(r"(?<![\w-])\^?pc-\d{1,4}\b")),
    ("ws-taxonomy-key", re.compile(r"^\s*#?\s*(?:profile|lane|vault_project|context_profile)\s*:", re.IGNORECASE)),
    ("ws-beacon", re.compile(r"WORKSPACE-BEACON|\[workspace: (?:LOADED|RULES-ONLY|UNREACHABLE)|<!-- ws-only -->")),
)
# Globs of tracked files that hold a neutral render (or a fixture of one); scanned by default.
WS_LEAK_GLOBS = ("*.neutral.md", "*.neutral.txt")


def _conduct_terms(root: Path) -> list[str]:
    """The context-profile names (workspace taxonomy) from the declared table; [] if unreadable."""
    try:
        obj = json.loads((root / REMOTES_REL).read_text(encoding="utf-8"))
        return [t for t in obj.get("conduct_order") or [] if isinstance(t, str) and t]
    except (OSError, ValueError):
        return []


def workspace_leak_scan(text: str, *, terms: Optional[list[str]] = None) -> list[tuple[int, str]]:
    """(line, rule) hits; matched text is never returned. terms: extra taxonomy words (profile names)."""
    term_rx = None
    if terms is None:
        terms = _conduct_terms(ROOT)
    if terms:
        term_rx = re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(t) for t in terms) + r")(?![\w-])")
    hits: list[tuple[int, str]] = []
    for i, line in enumerate(text.splitlines(), 1):
        for name, rx in WS_LEAK_RULES:
            if rx.search(line):
                hits.append((i, name))
        if term_rx is not None and term_rx.search(line):
            hits.append((i, "ws-taxonomy-term"))
    return hits


def run_workspace_leak(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve() if args.root else ROOT
    terms = _conduct_terms(root)
    sources: list[tuple[str, str]] = []
    if args.stdin:
        sources.append(("<stdin>", sys.stdin.read()))
    targets = [Path(p) for p in args.paths]
    if not targets and not args.stdin:
        raw = _git_out(root, "ls-files", "-z") or b""
        for rel in raw.decode("utf-8", errors="replace").split("\0"):
            if rel and any(fnmatchcase(Path(rel).name, g) for g in WS_LEAK_GLOBS):
                targets.append(root / rel)
    for t in targets:
        try:
            sources.append((str(t), t.read_text(encoding="utf-8")))
        except (OSError, UnicodeDecodeError):
            print(f"{t}: unreadable", file=sys.stderr)
            return 2
    found = {name: workspace_leak_scan(text, terms=terms) for name, text in sources}
    total = sum(len(v) for v in found.values())
    if args.json:
        print(_dump({"schema_version": 1, "cmd": WS_LEAK_CLASS, "files": len(sources),
                     "hits": [{"path": n, "line": ln, "rule": r} for n, v in found.items() for ln, r in v]}), end="")
    else:
        for name, hits in found.items():
            for line, rule in hits:
                print(f"{name}:{line} {rule}")
        print(f"workspace-leak: {len(sources)} file(s), {total} hit(s)")
    return 1 if total else 0


# ---------------------------------------------------------------------------
# Fourth class: personal-content (I3, decision-remote-sessions-both-contexts). Personal-workspace
# content in what an agent commits to an employer repo: the reverse of employer-substance.
# ---------------------------------------------------------------------------

PC_CLASS = "personal-content"
# (rule, blocks): a blocking rule is a signal no employer repo has a reason to carry; a notice rule can
# fire on ordinary code, so it is shown and never refuses a push.
PC_RULES: tuple[tuple[str, bool], ...] = (
    ("pc-vault-path", True), ("pc-beacon", True), ("pc-vault-ref", True), ("pc-session-marker", True),
    ("pc-personal-email", True), ("pc-personal-repo", True),
    ("pc-wikilink", False), ("pc-id", False), ("pc-taxonomy-term", False), ("pc-personal-term", False),
)
PC_BLOCKING = frozenset(r for r, b in PC_RULES if b)
_PC_RX = {
    "pc-vault-path": WS_LEAK_RULES[0][1],
    "pc-beacon": WS_LEAK_RULES[4][1],
    "pc-vault-ref": re.compile(r"\bvault:[A-Za-z0-9_.-]+"),
    "pc-session-marker": re.compile(r"^\s*SessionID:\s*\S|--- SESSION BLOCK ---|\bLive handoff\b"),
    "pc-wikilink": re.compile(r"\[\[[^\]\n]+\]\]"),
    "pc-id": re.compile(r"(?<![\w-])\^pc-\d{1,4}\b"),
}
_EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
PC_MAX_COMMITS = 500


class PcRules:
    """The personal markers from the declared tables: devices.json `personal_markers` (emails,
    email_domains, terms) and context-remotes.json (personal owners, the context-profile names)."""

    def __init__(self, root: Path) -> None:
        def load(rel: str) -> dict:
            try:
                return json.loads((root / rel).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return {}
        dev, rem = load(DEVICES_REL), load(REMOTES_REL)
        pm = dev.get("personal_markers") if isinstance(dev.get("personal_markers"), dict) else {}
        self.emails = {str(e).casefold() for e in pm.get("emails") or [] if isinstance(e, str)}
        self.domains = {str(d).casefold() for d in pm.get("email_domains") or [] if isinstance(d, str)}
        terms = [t for t in pm.get("terms") or [] if isinstance(t, str) and t.strip()]
        self.term_rx = re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(t) for t in terms) + r")(?![\w-])",
                                  re.IGNORECASE) if terms else None
        conduct = [t for t in rem.get("conduct_order") or [] if isinstance(t, str) and t]
        self.conduct_rx = re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(t) for t in conduct) + r")(?![\w-])") \
            if conduct else None
        pairs = [(str(o.get("host") or "").casefold(), str(o.get("owner") or "")) for o in rem.get("owners") or []
                 if isinstance(o, dict) and o.get("class") == "personal" and o.get("owner")]
        alts = [re.escape(h) + r"[/:]" + re.escape(o) + r"/" for h, o in pairs if h]
        self.repo_rx = re.compile(r"(?i)(?:" + "|".join(alts) + r")") if alts else None
        self.ok = bool(self.emails or self.domains or alts)

    def line_hits(self, line: str, *, markdown: bool) -> list[str]:
        out = [r for r in ("pc-vault-path", "pc-beacon", "pc-vault-ref", "pc-session-marker", "pc-id")
               if _PC_RX[r].search(line)]
        if markdown and _PC_RX["pc-wikilink"].search(line):
            out.append("pc-wikilink")  # TOML and Lua use [[...]] too, so only Markdown counts
        for m in _EMAIL_RX.finditer(line):
            if m.group(0).casefold() in self.emails or m.group(1).casefold() in self.domains:
                out.append("pc-personal-email")
                break
        if self.repo_rx is not None and self.repo_rx.search(line):
            out.append("pc-personal-repo")
        if self.conduct_rx is not None and self.conduct_rx.search(line):
            out.append("pc-taxonomy-term")
        if self.term_rx is not None and self.term_rx.search(line):
            out.append("pc-personal-term")
        return out

    def scan_text(self, text: str, *, markdown: bool = True) -> list[tuple[int, str]]:
        return [(i, r) for i, line in enumerate(text.splitlines(), 1) for r in self.line_hits(line, markdown=markdown)]


def _is_md(path: str) -> bool:
    return path.lower().endswith((".md", ".markdown", ".mdx"))


def _scan_patch(rules: PcRules, patch: str, where: str) -> list[dict]:
    """Hits on the lines a unified diff (-U0) adds; deleted and unchanged lines never count."""
    hits: list[dict] = []
    path, line_no = None, 0
    for raw in patch.splitlines():
        if raw.startswith("+++ "):
            tgt = raw[4:].strip()
            path = None if tgt == "/dev/null" else (tgt[2:] if tgt.startswith("b/") else tgt)
            continue
        if raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            line_no = int(m.group(1)) if m else 0
            continue
        if path is None or raw.startswith(("--- ", "diff ", "index ", "\\")):
            continue
        if raw.startswith("+"):
            if not (Path(path).name in SKIP_NAMES or Path(path).suffix.lower() in SKIP_SUFFIXES):
                for r in rules.line_hits(raw[1:], markdown=_is_md(path)):
                    hits.append({"where": where, "path": path, "line": line_no, "rule": r})
            line_no += 1
    return hits


def personal_scan_commits(repo: Path, commits: list[str], *, root: Optional[Path] = None) -> dict:
    """{ok, blocking: [hit], notices: [hit], commits, error}: the added lines and the message of each commit.
    A hit is {where (commit sha), path (or 'message'), line, rule}; matched text is never kept."""
    rules = PcRules(root or ROOT)
    out: dict = {"ok": True, "blocking": [], "notices": [], "commits": 0, "error": None}
    if not rules.ok:
        out.update(ok=False, error="personal markers unreadable (devices.json / context-remotes.json)")
        return out
    for sha in commits[:PC_MAX_COMMITS]:
        msg = _decode_text(_git_out(repo, "log", "-1", "--format=%B", sha))
        patch = _decode_text(_git_out(repo, "show", "--format=", "--no-color", "--no-ext-diff", "-U0", sha))
        if msg is None and patch is None:
            out.update(ok=False, error=f"commit {sha[:12]} unreadable")
            continue
        out["commits"] += 1
        hits = [{"where": sha, "path": "message", "line": ln, "rule": r}
                for ln, r in rules.scan_text(msg or "", markdown=False)]
        hits += _scan_patch(rules, patch or "", sha)
        for h in hits:
            out["blocking" if h["rule"] in PC_BLOCKING else "notices"].append(h)
    if len(commits) > PC_MAX_COMMITS:
        out["error"] = f"only the first {PC_MAX_COMMITS} of {len(commits)} commits were scanned"
    return out


def personal_hit_words(h: dict) -> str:
    where = "message" if h["path"] == "message" else f"{h['path']}:{h['line']}"
    return f"{h['where'][:12]} {where} {h['rule']}"


def run_personal(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve() if args.root else ROOT
    rules = PcRules(root)
    if not rules.ok:
        print("personal-content: personal markers unreadable", file=sys.stderr)
        return 2
    if args.stdin or args.paths:
        sources = [("<stdin>", sys.stdin.read())] if args.stdin else []
        for t in args.paths:
            try:
                sources.append((t, Path(t).read_text(encoding="utf-8")))
            except (OSError, UnicodeDecodeError):
                print(f"{t}: unreadable", file=sys.stderr)
                return 2
        hits = [{"where": "-", "path": n, "line": ln, "rule": r}
                for n, text in sources for ln, r in rules.scan_text(text, markdown=_is_md(n) or n == "<stdin>")]
        res = {"ok": True, "commits": 0, "error": None,
               "blocking": [h for h in hits if h["rule"] in PC_BLOCKING],
               "notices": [h for h in hits if h["rule"] not in PC_BLOCKING]}
    else:
        repo = Path(args.repo or ".").resolve()
        rng = args.range or "@{upstream}..HEAD"
        raw = _git_out(repo, "rev-list", "--reverse", rng)
        if raw is None:
            print(f"personal-content: cannot read the range {rng} in {repo}", file=sys.stderr)
            return 2
        res = personal_scan_commits(repo, raw.decode().split(), root=root)
    if args.json:
        print(_dump({"schema_version": 1, "cmd": PC_CLASS, **res}), end="")
    else:
        for h in res["blocking"]:
            print(f"BLOCK  {personal_hit_words(h)}")
        for h in res["notices"]:
            print(f"notice {personal_hit_words(h)}")
        if res["error"]:
            print(f"personal-content: {res['error']}", file=sys.stderr)
        print(f"personal-content: {res['commits']} commit(s), {len(res['blocking'])} blocking, "
              f"{len(res['notices'])} notice(s)")
    if res["blocking"]:
        return 1
    return 2 if not res["ok"] else 0


# ---------------------------------------------------------------------------
# machine-path class. A home-folder path with a real account name in a shared layer breaks on
# every other device. Counts ratchet against a baseline that may only shrink.
# ---------------------------------------------------------------------------

MP_CLASS = "machine-path"
MP_BASELINE_REL = "02-shared-references/machine-path-baseline.json"
# History and working records say where things ran; that is their job, so they are not scanned.
MP_SKIP_PREFIXES = ("07-projects/", "05-artifacts/", "06-context/session-log", "06-context/sessions/",
                    "06-context/agent-memory/")
# Names that stand for "whoever you are". Compared lower-case.
MP_PLACEHOLDERS = frozenset({"runner", "shared", "public", "user", "username", "you", "yourname", "me",
                             "name", "example", "someone", "fixture", "test", "xxx"})
_MP_RX = re.compile(r"(?:/(?:Users|home)/|\b[A-Za-z]:\\{1,2}Users\\{1,2})([A-Za-z0-9._-]+)(?=[/\\])")


def machine_path_lines(text: str) -> list[int]:
    """1-based line numbers holding a home-folder path with a real account name. One per hit."""
    out: list[int] = []
    for i, line in enumerate(text.splitlines(), 1):
        for m in _MP_RX.finditer(line):
            name = m.group(1)
            if name.lower() in MP_PLACEHOLDERS or not _ALNUM.search(name):
                continue
            out.append(i)
    return out


def machine_path_scan(root: Path) -> dict[str, list[int]]:
    """{rel: [line, …]} over the shared layers. Tracked files in a checkout; every file otherwise."""
    # The scope filter runs on the name, before anything touches the file: out-of-scope folders
    # may be unreadable on this machine (a sandboxed agent cannot open employer project folders).
    listed = _git_out(root, "ls-files", "-z")
    if listed:
        rels = [r for r in listed.decode("utf-8", errors="replace").split("\0") if r]
    else:
        rels = [f.relative_to(root).as_posix() for f in sorted(root.rglob("*")) if f.is_file()]
    found: dict[str, list[int]] = {}
    for rel in rels:
        if rel == MP_BASELINE_REL or rel.startswith(MP_SKIP_PREFIXES) or skip_rel(rel):
            continue
        path = root / rel
        try:
            if not path.is_file():
                continue
            data = path.read_bytes()
        except OSError:
            continue
        if len(data) > MAX_BYTES or b"\0" in data[:8192]:
            continue
        lines = machine_path_lines(data.decode("utf-8", errors="replace"))
        if lines:
            found[rel] = lines
    return found


def run_machine_path(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve() if args.root else ROOT
    found = machine_path_scan(root)
    counts = {rel: len(lines) for rel, lines in sorted(found.items())}
    total = sum(counts.values())
    base_path = root / MP_BASELINE_REL
    base: Optional[dict] = None
    if base_path.is_file():
        try:
            base = json.loads(base_path.read_text(encoding="utf-8")).get("paths")
            if not isinstance(base, dict):
                raise ValueError
        except (ValueError, AttributeError):
            print(f"machine-path: baseline unreadable ({MP_BASELINE_REL})", file=sys.stderr)
            return 2
    grew = sorted((rel, n, int(base.get(rel, 0))) for rel, n in counts.items()
                  if base is not None and n > int(base.get(rel, 0)))
    below = 0 if base is None else sum(1 for rel, cap in base.items() if counts.get(rel, 0) < int(cap))
    env = {"class": MP_CLASS, "files": len(counts), "total": total, "paths": counts,
           "growth": [{"path": r, "count": n, "baseline": c} for r, n, c in grew], "below_baseline": below}

    if args.write_baseline:
        if grew:
            for r, n, c in grew:
                print(f"  ✗ {r} {n} > baseline {c}", file=sys.stderr)
            print("machine-path: refusing to rewrite a baseline that would grow", file=sys.stderr)
            return 1
        base_path.parent.mkdir(parents=True, exist_ok=True)
        base_path.write_text(_dump({"schema": 1, "class": MP_CLASS, "total": total, "paths": counts}),
                             encoding="utf-8")
        print(f"✓ wrote {MP_BASELINE_REL} — {total} hit(s) in {len(counts)} file(s)")
        return 0
    if args.baseline_check:
        if base is None:
            print(f"machine-path: baseline absent ({MP_BASELINE_REL})", file=sys.stderr)
            return 3
        if args.json:
            print(json.dumps(env, indent=2))
        if grew:
            for r, n, c in grew:
                where = ",".join(str(x) for x in found[r])
                print(f"  ✗ {r} {n} > baseline {c} (lines {where})", file=sys.stderr)
            print(f"machine-path baseline EXCEEDED — {len(grew)} file(s). Write the path relative to the "
                  f"workspace root or with a placeholder (<name>); the baseline never grows", file=sys.stderr)
            return 1
        if not args.json:
            print(f"OK machine-path — no file above the baseline ({total} hit(s) in {len(counts)} file(s))")
            if below:
                print(f"machine-path: {below} file(s) below the baseline; lower it: "
                      f"python3 09-tools/check-secrets.py --class {MP_CLASS} --write-baseline")
        return 0
    if args.json:
        print(json.dumps(env, indent=2))
    else:
        for rel, lines in sorted(found.items()):
            for ln in lines:
                print(f"{rel}:{ln}")
        print(f"machine-path (report): {total} hit(s) in {len(counts)} file(s)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Secret shape scan on tracked files")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--class", dest="klass", choices=["secrets", EMP_CLASS, WS_LEAK_CLASS, PC_CLASS, MP_CLASS], default="secrets")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--report", action="store_true")
    mode.add_argument("--baseline-check", action="store_true")
    mode.add_argument("--write-baseline", action="store_true")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--root", default="")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--stdin", action="store_true", help="workspace-leak: scan stdin")
    parser.add_argument("paths", nargs="*", help="workspace-leak / personal-content: files to scan")
    parser.add_argument("--repo", default="", help="personal-content: the employer checkout (default: here)")
    parser.add_argument("--range", default="", help="personal-content: commits to scan (default: @{upstream}..HEAD)")
    return parser


def main(argv: Optional[list[str]] = None, *, resolver: Any = "auto", home: Optional[Path] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    emp_only = args.report or args.baseline_check or args.write_baseline or args.staged or args.json or args.root
    if args.klass == MP_CLASS and (args.paths or args.stdin or args.repo or args.range):
        parser.error("machine-path takes --report/--baseline-check/--write-baseline, --json and --root only")
    if args.klass == WS_LEAK_CLASS:
        if args.report or args.baseline_check or args.write_baseline or args.staged:
            parser.error("workspace-leak takes paths, --stdin, --json and --root only")
        return run_workspace_leak(args)
    if args.klass == PC_CLASS:
        if args.report or args.baseline_check or args.write_baseline or args.staged:
            parser.error("personal-content takes --repo/--range, paths, --stdin, --json and --root only")
        return run_personal(args)
    if args.repo or args.range:
        parser.error("--repo and --range need --class personal-content")
    if args.paths or args.stdin:
        parser.error("paths and --stdin need --class workspace-leak or personal-content")
    if args.klass == MP_CLASS:
        if args.staged:
            parser.error("machine-path scans the full tree; --staged is not supported")
        return run_machine_path(args)
    if args.klass == EMP_CLASS:
        return run_employer(args, resolver=_resolver() if resolver == "auto" else resolver, home=home)
    if emp_only:
        parser.error("--report/--baseline-check/--write-baseline/--staged/--json/--root need --class employer-substance")
    return secrets_main()


# ---------------------------------------------------------------------------
# --self-test (fakes profile_resolve; synthetic owners in temp dirs only)
# ---------------------------------------------------------------------------

FIXTURES = TOOLS / "fixtures" / "employer_substance"
DEVICES_REL = "02-shared-references/devices.json"


class _FakeResolver:
    """Stands in for profile_resolve until T2 lands (3d parallel-wave rule)."""

    class TableError(ValueError):
        pass

    def __init__(self, home: Path, *, broken: bool = False) -> None:
        self.home = home
        self.broken = broken

    def load_table(self, name: str, *, root: Optional[Path] = None) -> dict:
        if self.broken:
            raise self.TableError("fixture: broken table")
        path = Path(root or ROOT) / (DEVICES_REL if name == "devices" else REMOTES_REL)
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise self.TableError(str(exc)) from None

    def ws_paths(self, *, home: Optional[Path] = None) -> dict:
        base = Path(home or self.home) / ".config" / "snds-workspace"
        return {"base": base, "telemetry": base / "telemetry", "control": base / "control"}


def _run_captured(argv: list[str], resolver: Any, home: Path) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = main(argv, resolver=resolver, home=home)
        except SystemExit as exc:  # argparse usage errors
            rc = int(exc.code or 0)
    return rc, out.getvalue() + err.getvalue()


def self_test() -> int:
    failures: list[str] = []
    passed = 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal passed
        if cond:
            passed += 1
        else:
            failures.append(f"{name}{(' — ' + detail) if detail else ''}")

    planted_markers = json.loads((FIXTURES / "planted-markers.json").read_text(encoding="utf-8"))["markers"]

    def leaks(text: str) -> list[str]:
        return [m for m in planted_markers if m.lower() in text.lower()]

    # Secrets class unchanged.
    check("secrets: planted key still flagged",
          any(n == "aws-access-key" for n, _ in findings_in_text("k=" + "AKIA" + "FAKESECRETTEST99\n")))
    check("secrets: clean prose passes", findings_in_text("No keys here.\n") == [])

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        home = tmp / "home"
        (home / ".config" / "snds-workspace" / "telemetry").mkdir(parents=True)
        root = tmp / "vault"
        (root / "notes").mkdir(parents=True)
        (root / Path(REMOTES_REL).parent).mkdir(parents=True)
        shutil.copy(FIXTURES / "context-remotes.json", root / REMOTES_REL)
        shutil.copy(FIXTURES / "planted.md", root / "notes" / "planted.md")
        shutil.copy(FIXTURES / "clean.md", root / "notes" / "clean.md")
        shutil.copy(FIXTURES / "devices.json", root / DEVICES_REL)
        fake = _FakeResolver(home)
        rules = load_emp_rules(fake, root)

        # Planted URL, path and slug are flagged, at the lines the fixture declares.
        expect = json.loads((FIXTURES / "expected.json").read_text(encoding="utf-8"))
        got = rules.scan_text((root / "notes" / "planted.md").read_text(encoding="utf-8"))
        got_pairs = sorted([line, rule] for line, rule in got)
        check("planted hits match expected.json", got_pairs == sorted(expect["planted.md"]),
              f"got {got_pairs}")
        for rule in ("emp-url", "emp-path", "emp-slug", "emp-quote"):
            check(f"planted: {rule} flagged", any(r == rule for _, r in got))

        # emp-email (D-W1-5): full addresses on the declared mail domain count, any case; bare
        # mentions, handles, hosts, subdomains, lookalikes and other domains never do.
        got = rules.scan_text((FIXTURES / "email.md").read_text(encoding="utf-8"))
        got_pairs = sorted([line, rule] for line, rule in got)
        check("email hits match expected.json", got_pairs == sorted(expect["email.md"]), f"got {got_pairs}")
        check("email rule reads the devices table", rules.mail_domains == ["acme-mail.example"],
              str(len(rules.mail_domains)))
        no_dom = EmpRules(json.loads((FIXTURES / "context-remotes.json").read_text(encoding="utf-8")))
        check("no mail domain → address check is a no-op",
              no_dom.scan_text((FIXTURES / "email.md").read_text(encoding="utf-8")) == [])

        # Allowlisted owner-level tokens and non-employer owners pass.
        clean = rules.scan_text((root / "notes" / "clean.md").read_text(encoding="utf-8"))
        check("allowlisted owner-level tokens pass", clean == [], f"got {clean}")

        # Excluded files are never scanned.
        (root / BASELINE_REL).parent.mkdir(parents=True, exist_ok=True)
        found = emp_scan(rules, root)
        check("context-remotes.json excluded", REMOTES_REL not in found)

        # Report mode: exit 0, output is path:line rule only, never the planted text.
        rc, text = _run_captured(["--class", EMP_CLASS, "--report", "--root", str(root)], fake, home)
        check("report exits 0", rc == 0, f"rc={rc}")
        check("report prints path:line rule", "notes/planted.md:" in text and " emp-url" in text)
        check("report never prints planted text", not leaks(text), f"leaked {leaks(text)}")
        rc, text = _run_captured(["--class", EMP_CLASS, "--report", "--json", "--root", str(root)], fake, home)
        check("json report exits 0", rc == 0)
        check("json never prints planted text", not leaks(text), f"leaked {leaks(text)}")
        try:
            env = json.loads(text)
            check("json envelope", env.get("schema_version") == 1 and env.get("cmd") == EMP_CLASS)
        except ValueError:
            check("json envelope parses", False, text[:80])

        # Tables unreadable → exit 2 (resolver absent, or load_table raising).
        rc, _ = _run_captured(["--class", EMP_CLASS, "--report", "--root", str(root)], None, home)
        check("no resolver → exit 2", rc == 2, f"rc={rc}")
        rc, _ = _run_captured(["--class", EMP_CLASS, "--report", "--root", str(root)],
                              _FakeResolver(home, broken=True), home)
        check("broken table → exit 2", rc == 2, f"rc={rc}")

        # Baseline: absent → 3; write → 0; check → 0.
        rc, _ = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("baseline absent → exit 3", rc == 3, f"rc={rc}")
        rc, text = _run_captured(["--class", EMP_CLASS, "--write-baseline", "--root", str(root)], fake, home)
        check("write-baseline creates", rc == 0 and (root / BASELINE_REL).is_file(), f"rc={rc}")
        check("write-baseline output never prints planted text", not leaks(text))
        base_bytes = (root / BASELINE_REL).read_bytes()
        check("baseline file never holds planted text", not leaks(base_bytes.decode("utf-8")))
        rc, _ = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("baseline-check holds", rc == 0, f"rc={rc}")
        check("baseline carries emp-email at zero",
              json.loads(base_bytes.decode("utf-8"))["totals"].get("emp-email") == 0)

        # One new address above a zero emp-email baseline blocks, and never prints the address.
        (root / "notes" / "addr.md").write_text("ping zz-planted@acme-mail.example\n", encoding="utf-8")
        rc, text = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("new address → baseline-check exit 1", rc == 1 and "notes/addr.md emp-email 1 > baseline 0" in text,
              f"rc={rc}")
        check("address output never prints the address", not leaks(text), f"leaked {leaks(text)}")
        (root / "notes" / "addr.md").write_text("config value only: acme-mail.example\n", encoding="utf-8")
        rc, _ = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("bare domain mention → baseline-check holds", rc == 0, f"rc={rc}")
        (root / "notes" / "addr.md").unlink()

        # Devices table absent → the address check is a no-op with a one-line notice (exit unchanged).
        (root / DEVICES_REL).rename(root / "devices.off")
        rc, text = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("no devices table → notice, exit 0", rc == 0 and "emp-email: skipped" in text, f"rc={rc}")
        (root / "devices.off").rename(root / DEVICES_REL)

        # Baseline growth → --baseline-check exits 1; --write-baseline refuses and leaves the file.
        grow = (FIXTURES / "growth.md").read_text(encoding="utf-8")
        (root / "notes" / "planted.md").write_text(
            (root / "notes" / "planted.md").read_text(encoding="utf-8") + grow, encoding="utf-8")
        (root / "notes" / "new.md").write_text(grow, encoding="utf-8")
        rc, text = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("growth → baseline-check exit 1", rc == 1, f"rc={rc}")
        check("growth output never prints planted text", not leaks(text))
        rc, _ = _run_captured(["--class", EMP_CLASS, "--write-baseline", "--root", str(root)], fake, home)
        check("write-baseline refuses growth", rc == 1, f"rc={rc}")
        check("refused write leaves baseline bytes", (root / BASELINE_REL).read_bytes() == base_bytes)

        # Shrink → rewrite allowed, and the ratchet tightens.
        (root / "notes" / "new.md").unlink()
        shutil.copy(FIXTURES / "clean.md", root / "notes" / "planted.md")
        rc, text = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("shrink → check passes and asks for a lower baseline",
              rc == 0 and "below the baseline; lower it" in text, f"rc={rc}")
        rc, _ = _run_captured(["--class", EMP_CLASS, "--write-baseline", "--root", str(root)], fake, home)
        check("write-baseline accepts shrink", rc == 0, f"rc={rc}")
        shrunk = json.loads((root / BASELINE_REL).read_text(encoding="utf-8"))
        check("shrunk baseline totals zero", all(v == 0 for v in shrunk["totals"].values()), str(shrunk["totals"]))
        check("baseline keys in schema order",
              list(shrunk) == ["schema_version", "generated_at", "generated_from", "rules", "totals", "paths"])
        shutil.copy(FIXTURES / "planted.md", root / "notes" / "planted.md")
        rc, _ = _run_captured(["--class", EMP_CLASS, "--baseline-check", "--root", str(root)], fake, home)
        check("re-planting after shrink → exit 1", rc == 1, f"rc={rc}")

        # Cache-derived slugs: printed separately, never change the exit code or the counts.
        shutil.copy(FIXTURES / "clean.md", root / "notes" / "planted.md")
        (root / "notes" / "cached.md").write_text(
            (FIXTURES / "cache-planted.md").read_text(encoding="utf-8"), encoding="utf-8")
        argv = ["--class", EMP_CLASS, "--baseline-check", "--root", str(root)]
        rc_before, text_before = _run_captured(argv + ["--json"], fake, home)
        shutil.copy(FIXTURES / "checkouts.json",
                    home / ".config" / "snds-workspace" / "telemetry" / "checkouts.json")
        rc_after, text_after = _run_captured(argv, fake, home)
        check("cache-derived line printed", "cache-derived: notes/cached.md:" in text_after, text_after[-200:])
        check("cache-derived never changes exit", rc_before == rc_after == 0, f"{rc_before} {rc_after}")
        check("cache-derived output never prints slugs", not leaks(text_after), f"leaked {leaks(text_after)}")
        rc_json, text_json = _run_captured(argv + ["--json"], fake, home)
        try:
            env_before, env_after = json.loads(text_before), json.loads(text_json)
            check("cache-derived never changes totals", env_before["totals"] == env_after["totals"])
            check("cache-derived flagged not compared",
                  env_after["cache_derived"]["compared_with_baseline"] is False
                  and len(env_after["cache_derived"]["hits"]) >= 1)
        except (ValueError, KeyError) as exc:
            check("cache-derived json", False, repr(exc))

        # Baseline pool: compaction moves hits from the session log into its archive. Moving them
        # passes and does not nag for a rewrite; a new hit in either file fails, named by the pool;
        # files outside a pool stay per-file.
        proot = tmp / "pool"
        (proot / "06-context").mkdir(parents=True)
        (proot / "notes").mkdir()
        (proot / Path(REMOTES_REL).parent).mkdir(parents=True)
        shutil.copy(FIXTURES / "context-remotes.json", proot / REMOTES_REL)
        shutil.copy(FIXTURES / "devices.json", proot / DEVICES_REL)
        log_rel, arch_rel = BASELINE_POOLS[0]
        planted_text = (FIXTURES / "planted.md").read_text(encoding="utf-8")
        (proot / log_rel).write_text(planted_text, encoding="utf-8")
        (proot / arch_rel).write_text("# archive\n", encoding="utf-8")
        (proot / "notes" / "a.md").write_text(planted_text, encoding="utf-8")
        pargv = ["--class", EMP_CLASS, "--baseline-check", "--root", str(proot)]
        rc, _ = _run_captured(["--class", EMP_CLASS, "--write-baseline", "--root", str(proot)], fake, home)
        check("pool: baseline written", rc == 0, f"rc={rc}")
        (proot / log_rel).write_text("# log\n", encoding="utf-8")
        (proot / arch_rel).write_text("# archive\n" + planted_text, encoding="utf-8")
        rc, text = _run_captured(pargv, fake, home)
        check("pool: log → archive move passes", rc == 0, f"rc={rc} {text[-200:]}")
        check("pool: a move does not ask for a lower baseline", "below the baseline" not in text, text[-200:])
        (proot / arch_rel).write_text("# archive\n" + planted_text + grow, encoding="utf-8")
        rc, text = _run_captured(pargv, fake, home)
        check("pool: new hit in the archive fails, named by the pool",
              rc == 1 and f"{log_rel}+{arch_rel}" in text, f"rc={rc}")
        check("pool: growth output never prints planted text", not leaks(text))
        (proot / arch_rel).write_text("# archive\n" + planted_text, encoding="utf-8")
        (proot / log_rel).write_text("# log\n" + grow, encoding="utf-8")
        rc, _ = _run_captured(pargv, fake, home)
        check("pool: new hit in the log fails", rc == 1, f"rc={rc}")
        (proot / log_rel).write_text("# log\n", encoding="utf-8")
        (proot / "notes" / "a.md").unlink()
        (proot / "notes" / "b.md").write_text(planted_text, encoding="utf-8")
        rc, _ = _run_captured(pargv, fake, home)
        check("pool: files outside a pool stay per-file", rc == 1, f"rc={rc}")

        # Override lines this machine cannot verify (no ssh-keygen): they allow nothing, and the
        # failure names them instead of asking for the content to be removed. New content, a count
        # above what the line names, and a line that could never verify keep the plain message.
        oroot = tmp / "override"
        (oroot / "notes").mkdir(parents=True)
        (oroot / Path(REMOTES_REL).parent).mkdir(parents=True)
        shutil.copy(FIXTURES / "context-remotes.json", oroot / REMOTES_REL)
        shutil.copy(FIXTURES / "devices.json", oroot / DEVICES_REL)
        (oroot / "notes" / "a.md").write_text("# nothing yet\n", encoding="utf-8")
        oargv = ["--class", EMP_CLASS, "--baseline-check", "--root", str(oroot)]
        rc, _ = _run_captured(["--class", EMP_CLASS, "--write-baseline", "--root", str(oroot)], fake, home)
        check("override: baseline written", rc == 0, f"rc={rc}")
        (oroot / "notes" / "a.md").write_text(planted_text, encoding="utf-8")
        named: dict[str, int] = {}
        for _line, rule in rules.scan_text(planted_text):
            named[rule] = named.get(rule, 0) + 1
        grow_rules = {rule for _line, rule in rules.scan_text(grow)}
        go = _gate_override()
        entry = {"id": "ovr-1", "gate": "H25", "reason": "r", "at": "t", "device": "dev-a", "surface": "s",
                 "sig": "not checked here",
                 "items": [{"path": "notes/a.md", "rule": r, "count": c} for r, c in sorted(named.items())]}
        (oroot / go.LEDGER_REL).write_text(json.dumps(entry) + "\n", encoding="utf-8")
        (oroot / go.SIGNERS_REL).write_text('dev-a namespaces="fixture" ssh-ed25519 AAAA\n', encoding="utf-8")
        plain, unverified = "Remove the employer content", "whose signature this machine cannot check"
        real_bin = go._keygen_bin
        try:
            go._keygen_bin = lambda: None
            rc, text = _run_captured(oargv, fake, home)
            check("unverified override → still exit 1", rc == 1, f"rc={rc}")
            check("unverified override → the failure says so",
                  unverified in text and "not verified here" in text, text[-300:])
            check("unverified override → never asks for the content to be removed", plain not in text)
            check("unverified override → output never prints planted text", not leaks(text))
            rc, text = _run_captured(oargv + ["--json"], fake, home)
            try:
                env, _end = json.JSONDecoder().raw_decode(text)
                check("unverified override → json marks every count",
                      rc == 1 and env["unverified_overrides"] == len(named) == len(env["growth"])
                      and all(g.get("override") == "unverified" for g in env["growth"]), f"rc={rc}")
            except (ValueError, KeyError) as exc:
                check("unverified override json", False, repr(exc))
            (oroot / "notes" / "b.md").write_text(grow, encoding="utf-8")
            rc, text = _run_captured(oargv, fake, home)
            check("new content beside an unverified override is still blamed",
                  rc == 1 and unverified in text
                  and f"EXCEEDED — {len(grow_rules)} (path, rule) count(s). {plain}" in text, text[-400:])
            (oroot / "notes" / "b.md").unlink()
            (oroot / "notes" / "a.md").write_text(planted_text + grow, encoding="utf-8")
            rc, text = _run_captured(oargv + ["--json"], fake, home)
            try:
                env, _end = json.JSONDecoder().raw_decode(text)
                over = [g for g in env["growth"] if g["count"] > named.get(g["rule"], 0)]
                rest = [g for g in env["growth"] if g not in over]
                check("a count above what the line names is still blamed",
                      rc == 1 and bool(over) and all("override" not in g for g in over)
                      and all(g.get("override") == "unverified" for g in rest)
                      and f"EXCEEDED — {len(over)} (path, rule) count(s). {plain}" in text, text[-400:])
            except (ValueError, KeyError) as exc:
                check("count above the line json", False, repr(exc))
            (oroot / "notes" / "a.md").write_text(planted_text, encoding="utf-8")
            (oroot / go.LEDGER_REL).write_text(json.dumps(dict(entry, sig="")) + "\n", encoding="utf-8")
            rc, text = _run_captured(oargv, fake, home)
            check("a line with no signature → plain message", rc == 1 and plain in text and unverified not in text,
                  text[-300:])
        finally:
            go._keygen_bin = real_bin
        if go._keygen_bin():   # with ssh-keygen, a line that does not verify is never softened
            (oroot / go.LEDGER_REL).write_text(json.dumps(entry) + "\n", encoding="utf-8")
            rc, text = _run_captured(oargv, fake, home)
            check("ssh-keygen present, line does not verify → plain message",
                  rc == 1 and plain in text and unverified not in text, text[-300:])

        # --staged reads the index, not the working tree.
        git_env = dict(os.environ, HOME=str(home), GIT_CONFIG_NOSYSTEM="1",
                       GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                       GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        repo = tmp / "repo"
        (repo / Path(REMOTES_REL).parent).mkdir(parents=True)
        shutil.copy(FIXTURES / "context-remotes.json", repo / REMOTES_REL)
        try:
            subprocess.run(["git", "init", "-q", str(repo)], env=git_env, check=True, timeout=20,
                           capture_output=True)
            (repo / "a.md").write_text((FIXTURES / "clean.md").read_text(encoding="utf-8"), encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "a.md"], env=git_env, check=True, timeout=20)
            (repo / "a.md").write_text((FIXTURES / "planted.md").read_text(encoding="utf-8"),
                                       encoding="utf-8")
            rc, text = _run_captured(["--class", EMP_CLASS, "--report", "--staged", "--root", str(repo)],
                                     fake, home)
            check("staged scan reads the clean index", rc == 0 and "a.md:" not in text, text[-200:])
            subprocess.run(["git", "-C", str(repo), "add", "a.md"], env=git_env, check=True, timeout=20)
            rc, text = _run_captured(["--class", EMP_CLASS, "--report", "--staged", "--root", str(repo)],
                                     fake, home)
            check("staged scan flags staged substance", rc == 0 and "a.md:" in text, text[-200:])
            rc, _ = _run_captured(["--class", EMP_CLASS, "--write-baseline", "--staged", "--root", str(repo)],
                                  fake, home)
            check("--staged --write-baseline is a usage error", rc == 2, f"rc={rc}")
        except (OSError, subprocess.SubprocessError) as exc:
            check("staged fixture git", False, repr(exc))

    # workspace-leak (H4): planted workspace-only content is flagged; the clean neutral fixture and
    # the template's neutral render pass; the workspace render of the same template does not.
    leak_dir = TOOLS / "fixtures" / "workspace_leak"
    terms = ["personal-solo", "sample-design", "sample-engineering"]
    planted = workspace_leak_scan((leak_dir / "planted.txt").read_text(encoding="utf-8"), terms=terms)
    want = sorted(tuple(x) for x in json.loads((leak_dir / "expected.json").read_text(encoding="utf-8"))["planted.txt"])
    check("workspace-leak: planted hits match expected.json", sorted(planted) == want, f"got {sorted(planted)}")
    for rule in ("ws-vault-path", "ws-vault-ref", "ws-pc-id", "ws-taxonomy-key", "ws-beacon", "ws-taxonomy-term"):
        check(f"workspace-leak: {rule} flagged", any(r == rule for _, r in planted))
    clean = workspace_leak_scan((leak_dir / "clean.neutral.txt").read_text(encoding="utf-8"), terms=terms)
    check("workspace-leak: clean neutral fixture passes", clean == [], f"got {clean}")
    try:
        import importlib.util as _ilu
        _sp = _ilu.spec_from_file_location("intent_run_ws", TOOLS / "intent-run.py")
        _ir = _ilu.module_from_spec(_sp)
        _sp.loader.exec_module(_ir)
        neutral = _ir.render_project_intent(neutral=True)
        full = _ir.render_project_intent(neutral=False)
        check("workspace-leak: template neutral render passes", workspace_leak_scan(neutral, terms=terms) == [])
        check("workspace-leak: neutral render has no profile:", "profile:" not in neutral)
        check("workspace-leak: workspace render is flagged", bool(workspace_leak_scan(full, terms=terms)))
    except (OSError, ImportError, AttributeError) as exc:
        check("workspace-leak: intent-run render import", False, repr(exc))
    rc, text = _run_captured(["--class", WS_LEAK_CLASS, str(leak_dir / "planted.txt")], None,
                             Path(tempfile.gettempdir()))
    check("workspace-leak CLI: planted → exit 1, path:line rule only", rc == 1 and "planted.txt:" in text
          and not leaks(text), f"rc={rc}")
    rc, _ = _run_captured(["--class", WS_LEAK_CLASS, str(leak_dir / "clean.neutral.txt")], None,
                          Path(tempfile.gettempdir()))
    check("workspace-leak CLI: clean → exit 0", rc == 0, f"rc={rc}")

    # personal-content (I3): synthetic tables from the identity fixtures; a real git range in a temp repo.
    with tempfile.TemporaryDirectory() as td:
        troot = Path(td) / "ws"
        id_fx = TOOLS / "fixtures" / "identity"
        for rel, src in ((DEVICES_REL, "devices.json"), (REMOTES_REL, "context-remotes.json")):
            (troot / rel).parent.mkdir(parents=True, exist_ok=True)
            (troot / rel).write_text((id_fx / src).read_text(encoding="utf-8"), encoding="utf-8")
        pcr = PcRules(troot)
        want = {1: {"pc-vault-path"}, 2: {"pc-personal-email"}, 3: {"pc-personal-repo"}, 4: {"pc-beacon"},
                5: {"pc-vault-ref"}, 6: {"pc-session-marker"}, 7: {"pc-wikilink"}, 8: {"pc-taxonomy-term"}}
        planted = ("See 06-context/x.md\nmail me@pat-sample.example\nhttps://github.com/pat-sample/ws/pull/1\n"
                   "<!-- WORKSPACE-BEACON v3 -->\nvault:99-sample\nSessionID: 2026-01-01-x\n[[note]]\n"
                   "personal-solo applies\n")
        got: dict = {}
        for ln, r in pcr.scan_text(planted, markdown=True):
            got.setdefault(ln, set()).add(r)
        check("personal-content: every planted marker is flagged", got == want, f"got {got}")
        clean = ('[[package]]\nname = "x"\nuser@acme-mail.example\nhttps://github.com/acme-corp/w\n'
                 "const profile = 1;\n")
        check("personal-content: TOML, employer addresses and employer URLs pass",
              pcr.scan_text(clean, markdown=False) == [], f"got {pcr.scan_text(clean, markdown=False)}")
        repo = Path(td) / "emp"
        genv = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", HOME=td, GIT_AUTHOR_NAME="F", GIT_AUTHOR_EMAIL="f@x.invalid",
                    GIT_COMMITTER_NAME="F", GIT_COMMITTER_EMAIL="f@x.invalid")

        def g(*a: str) -> str:
            return subprocess.run(["git", "-C", str(repo), *a], env=genv, capture_output=True, text=True,
                                  check=True).stdout.strip()
        repo.mkdir()
        g("init", "-q")
        (repo / "a.md").write_text("one\nSee 07-projects/x\n", encoding="utf-8")
        g("add", "a.md")
        g("commit", "-q", "-m", "first")
        (repo / "a.md").write_text("one\nclean now\n", encoding="utf-8")
        g("commit", "-q", "-am", "SessionID: 2026-01-01-x")
        shas = g("rev-list", "--reverse", "HEAD").split()
        res = personal_scan_commits(repo, shas, root=troot)
        hits = sorted((h["where"] == shas[0], h["path"], h["line"], h["rule"]) for h in res["blocking"])
        check("personal-content: added lines and messages per commit, deletions never count",
              hits == [(False, "message", 1, "pc-session-marker"), (True, "a.md", 2, "pc-vault-path")], f"got {hits}")
        res = personal_scan_commits(repo, shas[1:2], root=troot)
        check("personal-content: a commit that removes the path is not blamed for it",
              [h["rule"] for h in res["blocking"]] == ["pc-session-marker"], f"got {res['blocking']}")
        check("personal-content: unreadable markers refuse to judge", not PcRules(Path(td) / "none").ok)

    # Usage: employer-only flags without the class → exit 2.
    rc, _ = _run_captured(["--report"], None, Path(tempfile.gettempdir()))
    check("--report without --class → usage exit 2", rc == 2, f"rc={rc}")

    # machine-path: planted paths, placeholders, scope, and the shrink-only baseline. The account
    # name is built here so this file never trips its own lint.
    who = "al" + "ex"
    mac, lin, win = f"/Users/{who}/x", f"/home/{who}/x", "C:" + chr(92) + "Users" + chr(92) + who + chr(92) + "x"
    check("machine-path: mac, linux and windows home paths hit",
          machine_path_lines(f"a {mac}\nb\n{lin} and {win}\n") == [1, 3, 3])
    check("machine-path: placeholders and bare folders never count",
          not machine_path_lines("/Users/<name>/x /Users/you/x /home/runner/work /Users/.../x /Users/ ~/Users"))
    with tempfile.TemporaryDirectory() as td:
        mroot = Path(td)
        for rel, body in (("03-skills/a/SKILL.md", f"run {mac}\n"), ("09-tools/t.py", "ok\n"),
                          ("07-projects/p/SESSION-STATE.md", f"ran at {mac}\n"),
                          ("06-context/session-log.md", f"{lin}\n"), ("_archive/old.md", f"{mac}\n")):
            (mroot / rel).parent.mkdir(parents=True, exist_ok=True)
            (mroot / rel).write_text(body, encoding="utf-8")
        margv = ["--class", MP_CLASS, "--root", str(mroot)]
        check("machine-path: projects, logs and the archive are out of scope",
              machine_path_scan(mroot) == {"03-skills/a/SKILL.md": [1]})
        rc, _ = _run_captured(margv + ["--baseline-check"], None, mroot)
        check("machine-path: baseline absent → exit 3", rc == 3, f"rc={rc}")
        rc, _ = _run_captured(margv + ["--write-baseline"], None, mroot)
        check("machine-path: write-baseline creates", rc == 0 and (mroot / MP_BASELINE_REL).is_file(), f"rc={rc}")
        rc, text = _run_captured(margv + ["--baseline-check"], None, mroot)
        check("machine-path: baseline-check holds and never prints the path text", rc == 0 and who not in text, f"rc={rc}")
        (mroot / "09-tools/t.py").write_text(f"p = '{lin}'\n", encoding="utf-8")
        rc, text = _run_captured(margv + ["--baseline-check"], None, mroot)
        check("machine-path: a new hit → exit 1, named by file and line",
              rc == 1 and "09-tools/t.py 1 > baseline 0 (lines 1)" in text and who not in text, f"rc={rc}")
        mbase = (mroot / MP_BASELINE_REL).read_bytes()
        rc, _ = _run_captured(margv + ["--write-baseline"], None, mroot)
        check("machine-path: write-baseline refuses growth and leaves the file",
              rc == 1 and (mroot / MP_BASELINE_REL).read_bytes() == mbase, f"rc={rc}")
        (mroot / "09-tools/t.py").write_text("ok\n", encoding="utf-8")
        (mroot / "03-skills/a/SKILL.md").write_text("run it from the workspace root\n", encoding="utf-8")
        rc, text = _run_captured(margv + ["--baseline-check"], None, mroot)
        check("machine-path: a removed hit passes and asks for a lower baseline",
              rc == 0 and "below the baseline; lower it" in text, f"rc={rc}")
        rc, _ = _run_captured(margv + ["--write-baseline"], None, mroot)
        check("machine-path: write-baseline accepts shrink",
              rc == 0 and json.loads((mroot / MP_BASELINE_REL).read_text())["total"] == 0, f"rc={rc}")

    for f in failures:
        print(f"  ✗ {f}", file=sys.stderr)
    if failures:
        print(f"check-secrets self-test FAILED — {len(failures)} of {passed + len(failures)}", file=sys.stderr)
        return 1
    print(f"OK check-secrets self-test — {passed} checks")
    return 0


if __name__ == "__main__":
    if "--intent-cases" in sys.argv[1:]:  # the intent gate's replay (intent_cases.py)
        sys.path.insert(0, str(TOOLS))
        import intent_cases
        sys.exit(intent_cases.main(__file__))
    raise SystemExit(main())
