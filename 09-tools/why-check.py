#!/usr/bin/env python3
"""why-check.py — the why-check skill's L3 measurement (03-skills/why-check).

Checks the measurable shape of a why check written in a design note, spec, PR body or reply:

  section   a `## Why check` heading (any level from ## to ####)
  user job  a `**User job.**` line with text, written before the table
  table     a table whose header names the five columns: choice, why, whose, holds, verdict
  rows      at least one row, every cell filled (no blanks, `?`, `tbd`, `todo`, `...`)
  verdict   each verdict starts with keep, change, drop or unknown
  instead   every `change` says what instead (`change → …`, `change -> …` or `change: …`)

Whether each reason is *right* is judged, not measured: a reader who has not seen the reference
checks that each verdict follows from the user job (see the skill's "Measurement" section).

Usage:
  python3 09-tools/why-check.py <file.md> [...] [--json]
  python3 09-tools/why-check.py --self-test

Exit: 0 every file passes · 1 a check failed · 2 usage or unreadable file.
Stdlib only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^#{2,4}\s+why check\b.*$", re.I | re.M)
NEXT_HEADING = re.compile(r"^#{1,4}\s+\S", re.M)
USER_JOB = re.compile(r"\*\*User job\.?\*\*\.?\s*(\S.*)$", re.I | re.M)
COLUMNS = ("choice", "why", "whose", "holds", "verdict")
VERDICT = re.compile(r"^(keep|change|drop|unknown)\b", re.I)
INSTEAD = re.compile(r"^change\s*(→|->|:)\s*\S", re.I)
EMPTY = {"", "?", "tbd", "todo", "...", "…", "-", "—", "n/a"}


def _strip(text: str) -> str:
    """The text with frontmatter and fenced code removed."""
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            text = text[end + 5 :]
    return re.sub(r"```.*?```", "", text, flags=re.S)


def _cells(line: str) -> list[str]:
    # A quoted table (`> | … |`) counts too: the skill's own example is quoted.
    line = re.sub(r"^\s*>\s?", "", line).strip()
    if not line.startswith("|"):
        return []
    return [c.strip() for c in line.strip("|").split("|")]


def _section(text: str) -> str | None:
    m = HEADING.search(text)
    if not m:
        return None
    rest = text[m.end():]
    n = NEXT_HEADING.search(rest)
    return rest[: n.start()] if n else rest


def check(text: str) -> list[str]:
    body = _section(_strip(text))
    if body is None:
        return ["section: no `## Why check` heading"]
    fails: list[str] = []
    lines = body.splitlines()

    job = USER_JOB.search(body)
    table_at = next((i for i, l in enumerate(lines) if _cells(l)), None)
    if not job:
        fails.append("user job: no `**User job.**` line with text")
    elif table_at is not None and body[: job.start()].count("\n") > table_at:
        fails.append("user job: written after the table; name our user's job first")

    if table_at is None:
        return fails + ["table: no table in the section"]
    header = [c.lower() for c in _cells(lines[table_at])]
    cols: dict[str, int] = {}
    for want in COLUMNS:
        idx = next((i for i, h in enumerate(header) if want in h), None)
        if idx is None:
            fails.append(f"table: no column for '{want}'")
        else:
            cols[want] = idx
    if len(cols) < len(COLUMNS):
        return fails

    rows = []
    for l in lines[table_at + 1 :]:
        cells = _cells(l)
        if not cells:
            break
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    if not rows:
        fails.append("rows: the table has no rows")
    for n, cells in enumerate(rows, 1):
        cells = cells + [""] * (len(header) - len(cells))
        for want, idx in cols.items():
            if cells[idx].lower().strip("*_ ") in EMPTY:
                fails.append(f"rows: row {n} has an empty '{want}' cell")
        verdict = cells[cols["verdict"]].strip("*_ ")
        if verdict and verdict.lower() not in EMPTY:
            if not VERDICT.match(verdict):
                fails.append(f"verdict: row {n} verdict '{verdict}' is not keep, change, drop or unknown")
            elif verdict.lower().startswith("change") and not INSTEAD.match(verdict):
                fails.append(f"instead: row {n} says change but not what instead (`change → …`)")
    return fails


GOOD = """---
title: fixture
---

# Settings: model providers

## Why check

**User job.** Pick the model for a task in one glance, then get back to work.
**Source situation.** A multi-vendor reseller's settings page.

| Choice in the source | Why it likely exists | Whose reason | Holds for us? | Verdict |
|---|---|---|---|---|
| Claude grouped under OpenRouter | OpenRouter bills for many vendors | Their business | No: Claude is its own agent | change → list Claude as its own agent |
| Search before adding a provider | Hundreds of providers | Their scale | No: users want a few popular models | change -> popular models up front |
| Keys checked before saving | Bad keys fail late | Universal user need | Yes | keep |

## Next section

Text.
"""

PLANTED = {
    "no section": (GOOD.replace("## Why check", "## Notes"), "section: no"),
    "no user job": (GOOD.replace("**User job.** Pick the model for a task in one glance, then get back to work.\n", ""), "user job: no"),
    "user job after table": (
        GOOD.replace("**User job.** Pick the model for a task in one glance, then get back to work.\n", "")
        .replace("\n## Next section", "\n**User job.** Pick a model.\n\n## Next section"),
        "user job: written after",
    ),
    "no table": (GOOD.split("| Choice")[0] + "## Next section\n", "table: no table"),
    "missing whose column": (
        GOOD.replace("| Whose reason ", "| Owner ").replace("|---|---|---|---|---|", "|---|---|---|---|---|"),
        "no column for 'whose'",
    ),
    "empty cell": (GOOD.replace("| Their scale |", "|  |"), "row 2 has an empty 'whose'"),
    "tbd cell": (GOOD.replace("| Universal user need |", "| TBD |"), "row 3 has an empty 'whose'"),
    "bad verdict": (GOOD.replace("| keep |", "| maybe |"), "verdict: row 3"),
    "change without instead": (GOOD.replace("change → list Claude as its own agent", "change"), "instead: row 1"),
    "no rows": (
        re.sub(r"\| Claude.*?\| keep \|\n", "", GOOD, flags=re.S),
        "rows: the table has no rows",
    ),
}


def self_test() -> int:
    bad = 0
    g = check(GOOD)
    if g:
        print(f"FAIL  the good fixture fails: {g}")
        bad += 1
    else:
        print("ok    the good fixture passes")
    for name, (text, expect) in PLANTED.items():
        fails = check(text)
        if any(expect in f for f in fails):
            print(f"ok    caught: {name}")
        else:
            print(f"FAIL  missed: {name} (got {fails})")
            bad += 1
    # A quoted table (the skill's own example) counts; a fenced one is code, not a check.
    quoted = GOOD.replace("\n|", "\n> |").replace("\n**User", "\n> **User")
    if check(quoted):
        print(f"FAIL  quoted table refused: {check(quoted)}")
        bad += 1
    else:
        print("ok    quoted table passes")
    fenced = GOOD.replace("## Why check", "```\n## Why check").replace("## Next section", "```\n## Next section")
    if not check(fenced):
        print("FAIL  a fenced example counted as a real why check")
        bad += 1
    else:
        print("ok    fenced example is not a why check")
    print(f"why-check self-test: {'OK' if not bad else f'{bad} failure(s)'} — {len(PLANTED)} planted defects")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    as_json = "--json" in argv
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        print(__doc__.strip().splitlines()[0])
        print("usage: why-check.py <file.md> [...] [--json] | --self-test")
        return 2
    report: dict[str, list[str]] = {}
    for f in files:
        try:
            report[f] = check(Path(f).read_text(encoding="utf-8"))
        except OSError as e:
            print(f"why-check: {f}: {e}", file=sys.stderr)
            return 2
    if as_json:
        print(json.dumps(report, indent=2))
    else:
        for f, fails in report.items():
            print(f"{'ok  ' if not fails else 'FAIL'}  {f}")
            for x in fails:
                print(f"      {x}")
    return 1 if any(report.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
