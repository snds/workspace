#!/usr/bin/env python3
"""tracked-drift.py — tracked files changed or deleted by something other than a commit.

Why (2026-12-21): the Obsidian Copilot plugin deleted seven tracked skills and rewrote three
more on Sean's Mac. Nobody committed that. The main checkout stayed dirty, so the 5-minute
review-refresh timer went idle without a word and the workspace pin stopped moving after merges.
This check makes that visible: it lists every tracked path that differs from HEAD on the
default branch, and names the tool that most likely wrote it from
02-shared-references/tool-owned-paths.json.

  tracked-drift.py [--root PATH] [--branch main] [--rules FILE] [--json]    report; exit 1 if anything is flagged
  tracked-drift.py --self-test

A path is flagged when a tool rule or heuristic matches it (tools should never write tracked
files), or when it has sat uncommitted on the default branch for longer than grace_hours (work
left behind blocks the timer just the same). Other branches are skipped, because an agent's
work in progress lives there. Read-only: it never restores, commits or deletes anything.
The nightly upkeep runs it as a drift step, so a finding becomes a session-start card line.

Stdlib only; Python 3.9+. Exit 0 clean or skipped, 1 something flagged, 2 could not run.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import posixpath
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Optional

ROOT = Path(__file__).resolve().parents[1]
RULES = Path("02-shared-references") / "tool-owned-paths.json"


def git(root: Path, *args: str) -> tuple:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    return r.returncode, r.stdout


def match(path: str, globs: List[str]) -> bool:
    # fnmatch's * already crosses "/", so "a/**" and "a/*" both cover a whole folder.
    return any(fnmatch.fnmatchcase(path, g) or fnmatch.fnmatchcase(path, g.rstrip("*").rstrip("/"))
               for g in globs)


def split_frontmatter(text: str) -> tuple:
    """(front matter, body); front matter is '' when the file has none."""
    if not text.startswith("---\n"):
        return "", text
    end = text.find("\n---", 4)
    if end < 0:
        return "", text
    return text[:end + 4], text[end + 4:]


def frontmatter_only(root: Path, path: str) -> bool:
    if not path.endswith(".md"):
        return False
    rc, old = git(root, "show", f"HEAD:{path}")
    try:
        new = (root / path).read_bytes()
    except OSError:
        return False
    if rc != 0:
        return False
    ofm, obody = split_frontmatter(old.decode("utf-8", "replace"))
    nfm, nbody = split_frontmatter(new.decode("utf-8", "replace"))
    return bool(ofm or nfm) and ofm != nfm and obody == nbody


def deleted_link_target(root: Path, path: str) -> Optional[str]:
    """The target of a tracked symlink that is now gone, as a repo path; None otherwise."""
    rc, out = git(root, "ls-tree", "HEAD", "--", path)
    if rc != 0 or not out.startswith(b"120000"):
        return None
    rc, target = git(root, "show", f"HEAD:{path}")
    if rc != 0:
        return None
    t = target.decode("utf-8", "replace").strip()
    return posixpath.normpath(posixpath.join(posixpath.dirname(path), t))


def changed_paths(root: Path) -> Optional[List[tuple]]:
    rc, out = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=no")
    if rc != 0:
        return None
    items, parts, i = [], out.decode("utf-8", "replace").split("\0"), 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        xy, path = entry[:2], entry[3:]
        if "R" in xy or "C" in xy:
            i += 1          # the old name follows a rename or copy
        items.append((xy, path))
    return items


def classify(root: Path, xy: str, path: str, rules: dict, now: float) -> dict:
    deleted = "D" in xy
    item = {"path": path, "change": "deleted" if deleted else "changed", "tool": None, "fix": None}
    for rule in rules.get("rules") or []:
        if match(path, rule.get("globs") or []):
            item["tool"], item["fix"] = rule["tool"], rule.get("fix")
            break
    heur = rules.get("heuristics") or {}
    if item["tool"] is None and deleted:
        target = deleted_link_target(root, path)
        for h in heur.get("symlink_into") or []:
            if target and match(target, h.get("globs") or []):
                item["tool"] = h["tool"]
                item["fix"] = "A link the tool made into its own folder. Ignore it and untrack it."
                break
    if item["tool"] is None and not deleted and frontmatter_only(root, path):
        fm = heur.get("frontmatter_only") or {}
        item["tool"], item["fix"] = fm.get("tool"), fm.get("fix")
    try:
        item["age_h"] = round((now - (root / path).stat().st_mtime) / 3600, 1) if not deleted else None
    except OSError:
        item["age_h"] = None
    grace = float(rules.get("grace_hours") or 24)
    item["flagged"] = bool(item["tool"]) or deleted or (item["age_h"] is not None and item["age_h"] > grace)
    if item["flagged"] and not item["tool"]:
        item["tool"] = "unknown (a hand edit or an agent left it)"
        item["fix"] = "Commit it on a branch, or restore it with git restore."
    return item


def report(root: Path, branch: str, now: Optional[float] = None, rules_path: Optional[Path] = None) -> dict:
    now = time.time() if now is None else now
    rc, cur = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0:
        return {"ok": False, "error": "not a git checkout", "items": []}
    cur = cur.decode().strip()
    if cur != branch:
        return {"ok": True, "skipped": f"on {cur}, not {branch}", "items": []}
    try:
        rules = json.loads((rules_path or root / RULES).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        rules = {}
    paths = changed_paths(root)
    if paths is None:
        return {"ok": False, "error": "git status failed", "items": []}
    items = [classify(root, xy, p, rules, now) for xy, p in paths]
    flagged = [i for i in items if i["flagged"]]
    return {"ok": not flagged, "branch": cur, "items": items, "flagged": len(flagged)}


def summary(rep: dict) -> str:
    if rep.get("error"):
        return f"tracked-drift: could not run: {rep['error']}"
    if rep.get("skipped"):
        return f"tracked-drift: skipped, {rep['skipped']}"
    flagged = [i for i in rep["items"] if i["flagged"]]
    if not flagged:
        return "tracked-drift: main has no tracked changes outside a commit"
    tools: dict = {}
    for i in flagged:
        tools[i["tool"]] = tools.get(i["tool"], 0) + 1
    who = "; ".join(f"{n} by {t}" for t, n in sorted(tools.items(), key=lambda kv: -kv[1]))
    return (f"tracked-drift: {len(flagged)} tracked file(s) on main changed outside a commit ({who}). "
            "The refresh timer skips a dirty main. Run python3 09-tools/tracked-drift.py for the fixes")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--branch", default="main")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--rules", help="rules file (default: the checkout's own %s)" % RULES)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    rep = report(Path(a.root), a.branch, rules_path=Path(a.rules) if a.rules else None)
    if a.json:
        print(json.dumps(rep, indent=2))
    else:
        print(summary(rep))
        for i in rep["items"]:
            if i["flagged"]:
                print(f"  {i['change']:8} {i['path']}\n           likely: {i['tool']}. {i['fix'] or ''}")
    if rep.get("error"):
        return 2
    return 0 if rep["ok"] else 1


def self_test() -> int:
    import shutil
    import tempfile
    fails = 0

    def ok(name, cond, detail=""):
        nonlocal fails
        print(f"  {'ok  ' if cond else 'FAIL'} {name}" + (f" — {detail}" if detail and not cond else ""))
        fails += 0 if cond else 1

    tmp = Path(tempfile.mkdtemp(prefix="tracked-drift-test-"))
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    try:
        root = tmp / "ws"
        subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True, env=env)
        (root / RULES).parent.mkdir(parents=True)
        (root / RULES).write_text((ROOT / RULES).read_text(encoding="utf-8"), encoding="utf-8")
        (root / "copilot/skills/x").mkdir(parents=True)
        (root / "copilot/skills/x/SKILL.md").write_text("x\n")
        (root / ".claude/skills").mkdir(parents=True)
        os.symlink("../../copilot/skills/x", root / ".claude/skills/x")
        (root / "note.md").write_text("---\ntitle: a: b\n---\nbody\n")
        (root / "plain.md").write_text("one\n")
        (root / "fresh.md").write_text("one\n")
        subprocess.run(["git", "-C", str(root), "add", "-A"], check=True, env=env)
        subprocess.run(["git", "-C", str(root), "commit", "-qm", "base"], check=True, env=env)

        rep = report(root, "main")
        ok("clean main passes", rep["ok"] and not rep["items"], str(rep))

        shutil.rmtree(root / "copilot/skills/x")
        os.unlink(root / ".claude/skills/x")
        (root / "note.md").write_text('---\ntitle: "a: b"\n---\nbody\n')
        (root / "plain.md").write_text("two\n")
        (root / "fresh.md").write_text("two\n")
        old = time.time() - 48 * 3600
        os.utime(root / "plain.md", (old, old))
        rep = report(root, "main")
        by = {i["path"]: i for i in rep["items"]}
        ok("plugin folder delete named", by["copilot/skills/x/SKILL.md"]["tool"] == "Obsidian Copilot plugin")
        ok("link into plugin folder named", by[".claude/skills/x"]["tool"] == "Obsidian Copilot plugin",
           str(by.get(".claude/skills/x")))
        ok("front matter rewrite named", "properties" in (by["note.md"]["tool"] or ""), str(by["note.md"]))
        ok("old hand edit flagged", by["plain.md"]["flagged"] and by["plain.md"]["tool"].startswith("unknown"))
        ok("fresh hand edit not flagged", not by["fresh.md"]["flagged"])
        ok("not ok overall", not rep["ok"])
        ok("summary names the tool", "Obsidian Copilot plugin" in summary(rep), summary(rep))

        subprocess.run(["git", "-C", str(root), "checkout", "-q", "-b", "work"], check=True, env=env)
        rep = report(root, "main")
        ok("other branch skipped", rep["ok"] and rep.get("skipped"), str(rep))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"tracked-drift self-test: {'PASS' if not fails else f'{fails} FAIL'}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
