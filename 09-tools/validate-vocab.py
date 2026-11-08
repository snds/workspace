#!/usr/bin/env python3
"""
validate-vocab.py

Check `vocab.closed` (omnigraph review, Phase 0): a typed file's `status:` is one of its type's
values, so a view that filters on status never drops a file because of a spelling. One list per
type, and this file is its one home:

  project   planning · building · active · paused · archived

Every `07-projects/*/README.md` counts as a project, with or without `type: project`; so does any
other file whose front-matter says `type: project` (the scaffold template, for one).

  warn  a status outside its type's list, or a project with no status
        (fix: pick the value from the list; `_PROJECTS.md`'s views read exactly these)

Warn-only for now: the count can only go down, then `--strict` makes it fail (omnigraph's "tighten
in steps"). The summary counts each value, so a missing value shows up as a growing odd one.

Usage:
    python3 09-tools/validate-vocab.py            # warnings; exit 0
    python3 09-tools/validate-vocab.py --strict   # a warning fails (exit 1)
    python3 09-tools/validate-vocab.py --self-test
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
CHECK = "vocab.closed"
VOCAB: dict[str, tuple[str, ...]] = {
    "project": ("planning", "building", "active", "paused", "archived"),
}
SKIP = {".git", ".claude", ".obsidian", "node_modules", "_archive", ".smart-env"}


def _parser():
    """The vault's front-matter parser, from build-registry.py: one parser, not another copy."""
    spec = importlib.util.spec_from_file_location("build_registry", TOOLS / "build-registry.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.parse_frontmatter


PARSE = _parser()


def front_matter(text: str) -> dict | None:
    """A file's leading front-matter as a dict; None when it has none."""
    if not text.startswith("---"):
        return None
    return PARSE(text)


def targets(workspace: Path) -> list[tuple[Path, str]]:
    """Each file to check, with its type."""
    out: dict[Path, str] = {}
    projects = workspace / "07-projects"
    if projects.is_dir():
        for readme in sorted(projects.glob("*/README.md")):
            out[readme] = "project"
    for md in sorted(workspace.rglob("*.md")):
        if md in out or any(p in SKIP for p in md.relative_to(workspace).parts[:-1]):
            continue
        try:
            fm = front_matter(md.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        kind = (fm or {}).get("type")
        if isinstance(kind, str) and kind in VOCAB:
            out[md] = kind
    return sorted(out.items())


def check(workspace: Path) -> tuple[list[str], collections.Counter, int]:
    """The warnings, the count of each status per type, and how many files were checked."""
    warns: list[str] = []
    mix: collections.Counter = collections.Counter()
    found = targets(workspace)
    for path, kind in found:
        rel = path.relative_to(workspace).as_posix()
        fm = front_matter(path.read_text(encoding="utf-8", errors="replace"))
        allowed = VOCAB[kind]
        status = str((fm or {}).get("status") or "")
        mix[f"{kind}:{status or '(none)'}"] += 1
        if not fm:
            warns.append(f"{CHECK}: {rel}: no front-matter, so no {kind} status; "
                         f"add one with status: {' | '.join(allowed)}")
        elif not status:
            warns.append(f"{CHECK}: {rel}: no status; use one of {' | '.join(allowed)}")
        elif status not in allowed:
            warns.append(f"{CHECK}: {rel}: status {status!r} isn't a {kind} status; "
                         f"use one of {' | '.join(allowed)}")
    return warns, mix, len(found)


def self_test() -> int:
    cases = json.loads((TOOLS / "fixtures" / "vocab_closed" / "cases.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as d:
        ws = Path(d)
        for case in cases:
            path = ws / case["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(case["text"], encoding="utf-8")
        warns, mix, n = check(ws)
        assert n == sum(1 for c in cases if c["checked"]), (n, warns)
        for case in cases:
            hit = [w for w in warns if f": {case['path']}: " in w]
            assert bool(hit) == case["warns"], (case["path"], warns)
        assert mix["project:active"] >= 1, mix
    print("validate-vocab self-test: ok")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--strict", action="store_true", help="a warning fails")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    workspace = TOOLS.parent
    warns, mix, n = check(workspace)
    for w in warns:
        print(f"⚠ {w}")
    counts = ", ".join(f"{k.split(':', 1)[1]} {v}" for k, v in sorted(mix.items()))
    print(f"{CHECK}: {n} checked, {len(warns)} outside the list ({counts})")
    return 1 if args.strict and warns else 0


if __name__ == "__main__":
    sys.exit(main())
