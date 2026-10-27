#!/usr/bin/env python3
"""memory-mirror — copy what memory helpers capture into the workspace (decision-memory-helpers-mirrored).

A memory helper may keep its own store on any surface. The workspace must hold the same content,
marked as also stored by the helper. The helpers are declared in
`02-shared-references/memory-helpers.json` (one row each: reader, store, output folder); this tool
is surface-neutral and runs in the nightly fold phase. The one reader today, `claude-mem-sqlite`,
reads claude-mem's database read-only and writes its session summaries and saved notes ("Manual
memory") to `<out>/<project>/YYYY-MM.md`, with a generated `README.md` index. Automatic per-tool
observations are not mirrored.

Merge, never prune: records already in a month file are kept even after the helper drops them, so
the workspace never holds less than the helper did. Each record is keyed by an HTML comment
(`<!-- cm:summary:123 -->`, `<!-- cm:note:456 -->`).

Scrubbing at the boundary (every record, personal or employer):
- a record matching a term in the machine-local held list (the table's `deny_list`, one term per
  line, `#` comments; customer names and the like) is dropped;
- employer code, files, deep links, paths, slugs and mail addresses are masked with the H25 rules
  from `check-secrets.py`, then rescanned, so H25's baseline cannot grow;
- secret shapes, email addresses and phone numbers are masked;
- `[[` is escaped so a record never adds a wikilink to the vault graph.

Gate: nothing is written until GitHub reports the workspace repo private (`gh api`). `--dry-run`
works either way. `--skip-unavailable` (the nightly form) turns "no store on this device" and "gate
not confirmed" into a skip notice and exit 0, so a device or CI runner without the helper passes.

Usage:
  python3 09-tools/memory-mirror.py [--dry-run] [--skip-unavailable] [--json] [--helper ID]
                                    [--store PATH] [--repo OWNER/NAME]
  python3 09-tools/memory-mirror.py --self-test

Exit codes: 0 ok or skipped · 1 refused (repo not confirmed private) · 2 usage or unreadable input.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
HELPERS_REL = "02-shared-references/memory-helpers.json"
DEFAULT_REPO = "snds/workspace"
SKIP_TYPES = frozenset({"security_alert", "security_note", "sensitive"})
SUMMARY_FIELDS = (("request", "Request"), ("investigated", "Investigated"), ("learned", "Learned"),
                  ("completed", "Completed"), ("next_steps", "Next steps"), ("notes", "Notes"))

EMAIL_RX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RX = re.compile(r"(?<![\w.])(?:\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\w.])")
MARK_RX = re.compile(r"^<!-- cm:(summary|note):(\d+) -->$")


# ---- reused rules ---------------------------------------------------------------------------

def _load_check_secrets() -> Any:
    """check-secrets.py has a hyphen in its name, so it loads by path."""
    spec = importlib.util.spec_from_file_location("check_secrets", TOOLS / "check-secrets.py")
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


class Scrubber:
    """Masks employer repo detail, secrets, emails and phones; drops records with a held term."""

    def __init__(self, cs: Any, emp: Any, deny: list[str]) -> None:
        self.cs, self.emp = cs, emp
        self.deny = [t.lower() for t in deny]

    def denied(self, text: str) -> bool:
        low = text.lower()
        return any(t in low for t in self.deny)

    def _emp_line(self, line: str) -> str:
        e = self.emp
        for rx in e.url_rx:
            line = rx.sub("[employer link]", line)
        if e.path_rx is not None:
            line = e.path_rx.sub("[employer path]", line)
        for a, b in sorted(e._glob_path_spans(line), reverse=True):
            line = line[:a] + "[employer path]" + line[b:]
        if e.slug_rx is not None:
            line = e.slug_rx.sub("[employer repo]", line)
        if e.email_rx is not None:
            line = e.email_rx.sub("[email]", line)
        return line

    def scrub(self, text: str) -> str:
        lines = []
        for line in text.splitlines():
            line = self._emp_line(line)
            for _name, rx in self.cs.PATTERNS:
                line = rx.sub("[secret]", line)
            line = EMAIL_RX.sub("[email]", line)
            line = PHONE_RX.sub("[phone]", line)
            lines.append(line.replace("[[", "[\\["))
        out = "\n".join(lines)
        # Belt: whatever H25 or the secret scan still sees loses its whole line.
        bad = {i for i, _r in self.emp.scan_text(out)} | {i for _n, i in self.cs.findings_in_text(out)}
        if bad:
            out = "\n".join("[masked: employer repo detail]" if i in bad else l
                            for i, l in enumerate(out.splitlines(), 1))
        return out


def _home_path(raw: str) -> Path:
    return Path(os.path.expanduser(raw))


def load_helpers(root: Path) -> dict:
    return json.loads((root / HELPERS_REL).read_text(encoding="utf-8"))


def load_deny(p: Path) -> list[str]:
    if not p.is_file():
        return []
    return [t.strip() for t in p.read_text(encoding="utf-8").splitlines()
            if t.strip() and not t.strip().startswith("#")]


# ---- reading the helper ---------------------------------------------------------------------

def _project_key(name: str) -> str:
    """claude-mem names worktrees `Repo/branch-slug`; the repo is the folder."""
    head = (name or "unknown").split("/")[0].strip() or "unknown"
    return re.sub(r"[^A-Za-z0-9._-]+", "-", head)


def read_claude_mem(db: Path) -> list[dict]:
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        rows: list[dict] = []
        for r in con.execute("SELECT * FROM session_summaries ORDER BY created_at_epoch, id"):
            body = "\n".join(f"**{label}:** {r[k].strip()}" for k, label in SUMMARY_FIELDS
                             if r[k] and str(r[k]).strip())
            rows.append({"kind": "summary", "id": r["id"], "project": r["merged_into_project"] or r["project"],
                         "epoch": r["created_at_epoch"], "title": "session summary", "body": body,
                         "type": None})
        for r in con.execute("SELECT * FROM observations WHERE subtitle = 'Manual memory' "
                             "ORDER BY created_at_epoch, id"):
            rows.append({"kind": "note", "id": r["id"], "project": r["merged_into_project"] or r["project"],
                         "epoch": r["created_at_epoch"], "title": r["title"] or "saved note",
                         "body": (r["narrative"] or r["text"] or "").strip(), "type": r["type"]})
        return rows
    finally:
        con.close()


def _when(epoch: int) -> datetime:
    # claude-mem stores milliseconds.
    return datetime.fromtimestamp(epoch / 1000 if epoch > 10**11 else epoch, tz=timezone.utc)


# ---- context labels -------------------------------------------------------------------------

def classify(project: str, projects_root: Optional[Path]) -> str:
    """personal | employer | unknown, from the declared resolver on the local checkout."""
    if projects_root is None or not (projects_root / project).is_dir():
        return "unknown"
    try:
        out = subprocess.run([sys.executable, str(TOOLS / "profile_resolve.py"), "repo",
                              str(projects_root / project), "--format", "classify"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    word = (out.stdout.strip().splitlines() or ["unknown"])[-1].strip()
    return word if word in ("personal", "employer") else "unknown"


def _projects_root() -> Optional[Path]:
    try:
        sys.path.insert(0, str(TOOLS))
        import profile_resolve  # noqa: PLC0415

        return Path(profile_resolve.projects_root())
    except Exception:  # noqa: BLE001
        return None


def _device() -> str:
    try:
        sys.path.insert(0, str(TOOLS))
        import profile_resolve  # noqa: PLC0415

        return profile_resolve.device_label()
    except Exception:  # noqa: BLE001
        return "unknown device"


def repo_private(repo: str) -> tuple[bool, str]:
    try:
        out = subprocess.run(["gh", "api", f"repos/{repo}", "--jq", ".private"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"gh unavailable ({type(exc).__name__})"
    if out.returncode != 0:
        return False, "gh api failed: " + (out.stderr.strip().splitlines() or ["no detail"])[-1][:160]
    return out.stdout.strip() == "true", f"GitHub reports private={out.stdout.strip()}"


# ---- writing --------------------------------------------------------------------------------

def render_block(rec: dict, scrub: Scrubber, device: str, helper: str) -> str:
    when = _when(rec["epoch"]).strftime("%Y-%m-%d %H:%M UTC")
    ref = f"{'summary' if rec['kind'] == 'summary' else 'observation'} #{rec['id']}"
    title = scrub.scrub(rec["title"]).replace("\n", " ")
    return (f"<!-- cm:{rec['kind']}:{rec['id']} -->\n"
            f"### {when} · {title}\n"
            f"_Also stored by {helper} ({ref}, local store on {device})._\n\n"
            f"{scrub.scrub(rec['body'])}\n")


def parse_blocks(text: str) -> dict[tuple[str, int], str]:
    blocks: dict[tuple[str, int], str] = {}
    key: Optional[tuple[str, int]] = None
    buf: list[str] = []
    for line in text.splitlines():
        m = MARK_RX.match(line)
        if m:
            if key:
                blocks[key] = "\n".join(buf).rstrip() + "\n"
            key, buf = (m.group(1), int(m.group(2))), [line]
        elif key:
            buf.append(line)
    if key:
        blocks[key] = "\n".join(buf).rstrip() + "\n"
    return blocks


def month_file(helper: str, project: str, context: str, month: str, blocks: list[str]) -> str:
    return ("---\n"
            "type: agent-memory-mirror\n"
            f"helper: {helper}\n"
            f"project: {project}\n"
            f"context: {context}\n"
            f"month: {month}\n"
            "generated_by: 09-tools/memory-mirror.py\n"
            "---\n\n"
            f"# {helper} · {project} · {month}\n\n"
            f"> Generated by `09-tools/memory-mirror.py`; do not hand-edit. Every record below is **also "
            f"stored by {helper}**. Employer repo detail, secrets, emails and phone numbers are masked; "
            "records with a held customer term are left out (decision-memory-helpers-mirrored).\n\n"
            + "\n".join(blocks))


def mirror(records: list[dict], out: Path, scrub: Scrubber, device: str,
           context_of: Callable[[str], str], *, write: bool, helper: str) -> dict:
    groups: dict[tuple[str, str], list[dict]] = {}
    stats = {"summaries": 0, "notes": 0, "dropped_held_term": 0, "dropped_type": 0, "files": 0, "new": 0}
    for rec in records:
        if rec["type"] in SKIP_TYPES:
            stats["dropped_type"] += 1
            continue
        if scrub.denied(rec["title"] + "\n" + rec["body"]):
            stats["dropped_held_term"] += 1
            continue
        stats["summaries" if rec["kind"] == "summary" else "notes"] += 1
        groups.setdefault((_project_key(rec["project"]), _when(rec["epoch"]).strftime("%Y-%m")), []).append(rec)
    index: dict[str, dict] = {}
    contexts: dict[str, str] = {}
    for (project, month), recs in sorted(groups.items()):
        ctx = contexts.setdefault(project, context_of(project))
        path = out / project / f"{month}.md"
        old = parse_blocks(path.read_text(encoding="utf-8")) if path.is_file() else {}
        merged = dict(old)
        for rec in recs:
            key = (rec["kind"], rec["id"])
            if key not in merged:
                stats["new"] += 1
            merged[key] = render_block(rec, scrub, device, helper)
        order = sorted(merged, key=lambda k: (merged[k].splitlines()[1], k))
        text = month_file(helper, project, ctx, month, [merged[k] for k in order])
        stats["files"] += 1
        index.setdefault(project, {"context": ctx, "months": {}})["months"][month] = len(merged)
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                path.write_text(text, encoding="utf-8")
    if write and index:
        out.mkdir(parents=True, exist_ok=True)
        (out / "README.md").write_text(readme(index, helper), encoding="utf-8")
    stats["projects"] = len(index)
    return stats


def readme(index: dict[str, dict], helper: str) -> str:
    rows = []
    for project in sorted(index, key=str.lower):
        months = index[project]["months"]
        rows.append(f"| {project} | {index[project]['context']} | "
                    + ", ".join(f"[{m}]({project}/{m}.md) ({n})" for m, n in sorted(months.items(), reverse=True))
                    + " |")
    return ("---\n"
            "type: agent-memory-mirror-index\n"
            f"helper: {helper}\n"
            "generated_by: 09-tools/memory-mirror.py\n"
            "---\n\n"
            f"# {helper} mirror — index\n\n"
            f"Session summaries and saved notes from {helper}, mirrored by `python3 09-tools/memory-mirror.py`. "
            f"Every record is also stored by {helper}. Generated; do not hand-edit. Long-term memory tier: "
            "query on demand, never load at session start (decision-memory-helpers-mirrored).\n\n"
            "| Project | Context | Months (records) |\n|---|---|---|\n" + "\n".join(rows) + "\n")


# ---- entry points ---------------------------------------------------------------------------

READERS: dict[str, Callable[[Path], list[dict]]] = {"claude-mem-sqlite": read_claude_mem}


def _scrubber(root: Path, deny: Path) -> Scrubber:
    cs = _load_check_secrets()
    emp = cs.load_emp_rules(cs._resolver(), root)
    return Scrubber(cs, emp, load_deny(deny))


def _say(stats: dict, as_json: bool) -> None:
    if as_json:
        print(json.dumps(stats, indent=2))
        return
    if stats.get("skipped"):
        print(f"memory-mirror: {stats['helper']}: skipped ({stats['skipped']}).")
        return
    verb = "wrote" if stats["written"] else "would write"
    print(f"memory-mirror: {stats['helper']}: {verb} {stats['files']} files for {stats['projects']} projects "
          f"({stats['summaries']} summaries, {stats['notes']} saved notes, {stats['new']} new); "
          f"left out {stats['dropped_held_term']} with a held term, {stats['dropped_type']} sensitive. "
          f"Gate: {stats['gate']}.")


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="count what would be written; write nothing")
    ap.add_argument("--skip-unavailable", action="store_true",
                    help="no store on this device, or the gate not confirmed: a skip notice and exit 0")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--helper", help="mirror only this helper id")
    ap.add_argument("--store", type=Path, help="read this store instead of the table's (needs --helper)")
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.store and not a.helper:
        ap.error("--store needs --helper")
    try:
        table = load_helpers(ROOT)
        scrub = _scrubber(ROOT, _home_path(table.get("deny_list") or ""))
    except Exception as exc:  # noqa: BLE001
        print(f"memory-mirror: cannot read inputs ({type(exc).__name__}: {exc})", file=sys.stderr)
        return 2
    helpers = [h for h in table.get("helpers") or [] if not a.helper or h.get("id") == a.helper]
    if a.helper and not helpers:
        print(f"memory-mirror: no helper {a.helper!r} in {HELPERS_REL}", file=sys.stderr)
        return 2
    private, why = repo_private(a.repo)
    if not private and not a.dry_run and not a.skip_unavailable:
        print(f"memory-mirror: refused — the workspace repo is not confirmed private ({why}); nothing written.",
              file=sys.stderr)
        return 1
    write = private and not a.dry_run
    root_p, device, rc = _projects_root(), _device(), 0
    for h in helpers:
        hid, reader = h.get("id", "?"), READERS.get(h.get("reader", ""))
        store = a.store or _home_path(h.get("store") or "")
        base = {"helper": hid, "repo": a.repo, "private": private, "gate": why, "written": False}
        if reader is None:
            _say({**base, "skipped": f"no reader {h.get('reader')!r} in memory-mirror.py; not mirrored yet"}, a.json)
            continue
        if not store.is_file():
            _say({**base, "skipped": f"no store at {store} on this device"}, a.json)
            if not a.skip_unavailable:
                rc = 2
            continue
        if not private and not a.dry_run:
            _say({**base, "skipped": f"gate not confirmed: {why}"}, a.json)
            continue
        try:
            records = reader(store)
        except Exception as exc:  # noqa: BLE001
            print(f"memory-mirror: {hid}: cannot read its store ({type(exc).__name__}: {exc})", file=sys.stderr)
            rc = 2
            continue
        stats = mirror(records, ROOT / h["out"], scrub, device, lambda p: classify(p, root_p),
                       write=write, helper=hid)
        _say({**base, **stats, "written": write}, a.json)
    return rc


def self_test() -> int:
    cs = _load_check_secrets()

    class NoEmp:
        url_rx: list = []
        path_rx = slug_rx = None
        email_rx = re.compile(r"\b[\w.+-]+@corp\.example\b")

        def _glob_path_spans(self, line: str) -> list:
            return []

        def scan_text(self, text: str) -> list:
            return [(i, "emp-email") for i, l in enumerate(text.splitlines(), 1) if self.email_rx.search(l)]

    s = Scrubber(cs, NoEmp(), ["Acme Retail"])
    fails = []

    def ok(cond: bool, what: str) -> None:
        if not cond:
            fails.append(what)

    out = s.scrub("mail jo@corp.example or me@x.io, call 415-555-0134, key sk-ant-" + "a" * 24 + " [[link]]")
    ok("@" not in out, "emails masked")
    ok("[phone]" in out, "phone masked")
    ok("sk-ant-" not in out and "[secret]" in out, "secret masked")
    ok("[[" not in out, "wikilink escaped")
    ok(s.denied("met with acme retail buyers"), "held term drops a record")
    ok(not s.denied("nothing here"), "clean record kept")
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "m.db"
        con = sqlite3.connect(db)
        con.executescript(
            "CREATE TABLE session_summaries (id INTEGER, project TEXT, merged_into_project TEXT, request TEXT,"
            " investigated TEXT, learned TEXT, completed TEXT, next_steps TEXT, notes TEXT, created_at_epoch INTEGER);"
            "CREATE TABLE observations (id INTEGER, project TEXT, merged_into_project TEXT, title TEXT, subtitle TEXT,"
            " narrative TEXT, text TEXT, type TEXT, created_at_epoch INTEGER);"
            "INSERT INTO session_summaries VALUES (1,'Legion/wt-1',NULL,'fix stars',NULL,'learned x',NULL,NULL,NULL,1761350400000);"
            "INSERT INTO session_summaries VALUES (2,'Legion',NULL,'Acme Retail call',NULL,NULL,NULL,NULL,NULL,1761350500000);"
            "INSERT INTO observations VALUES (7,'Legion',NULL,'pref','Manual memory','use tabs',NULL,'discovery',1761350600000);"
            "INSERT INTO observations VALUES (8,'Legion',NULL,'auto','Bash','not mirrored',NULL,'discovery',1761350600000);")
        con.commit()
        con.close()
        recs = read_claude_mem(db)
        ok(len(recs) == 3, "summaries + saved notes only")
        out_dir = Path(d) / "out"
        st = mirror(recs, out_dir, s, "test device", lambda p: "personal", write=True, helper="claude-mem")
        f = out_dir / "Legion" / "2025-10.md"
        ok(f.is_file() and st["dropped_held_term"] == 1, "worktree folds into repo; held term dropped")
        body = f.read_text() if f.is_file() else ""
        ok(body.count("Also stored by claude-mem") == 2, "each record annotated")
        # merge, never prune: a record the helper dropped stays in the mirror
        st2 = mirror([r for r in recs if r["id"] != 7], out_dir, s, "test device", lambda p: "personal", write=True, helper="claude-mem")
        ok("cm:note:7" in f.read_text() and st2["new"] == 0, "merge keeps dropped records")
        ok((out_dir / "README.md").is_file(), "index written")
    print("memory-mirror self-test: " + ("ok" if not fails else "FAIL " + "; ".join(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
