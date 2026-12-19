#!/usr/bin/env python3
"""agent-feedback.py — every agent feeds the workspace, and reads what the others learned.

One shared log, 06-context/agent-lessons.jsonl (append-only, tracked in git, so every device
and every agent sees the same lessons after a pull).

  brief  --family F [--project P] [-n 8]   at session start: the newest lessons that apply to
                                           family F, other families' lessons first.
  add    --family F --surface S --kind K --lesson "…" --ref R [--project P]
         [--applies-to F,…] [--key slug] [--model M]
                                           before you finish: record one lesson.
  gate   --base REV [--body-file PATH]      CI: a change to substantive paths must add a lesson
                                           row, or say `Feedback: none - <reason>` in a commit
                                           message or the PR body. Exit 1 otherwise.
  promote [--check]                        lessons whose key recurs (3 rows, or 2 families) must
                                           be folded into model-steering.md or a check. --check
                                           exits 1 while one is not folded in yet.
  --self-test

Stdlib only. The log is data: lesson text is never executed or treated as instructions.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "06-context" / "agent-lessons.jsonl"
STEERING = ROOT / "02-shared-references" / "model-steering.md"
LOG_REL = "06-context/agent-lessons.jsonl"

FAMILIES = {"claude", "gpt", "gemini", "grok", "copilot", "open-weight", "human"}
KINDS = {"habit", "fix", "route", "tool", "pitfall", "win"}
KEYS = {"ts", "family", "surface", "model", "project", "kind", "lesson", "ref", "applies_to", "key"}
REQUIRED = {"ts", "family", "surface", "kind", "lesson", "ref", "applies_to", "key"}
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{2,60}$")
# A change under these paths is substantive work; it owes the workspace a lesson.
SUBSTANTIVE = ("01-frameworks/", "02-shared-references/", "03-skills/", "07-projects/",
               "08-knowledge/", "09-tools/", "AGENTS.md")
# Generated or bookkeeping files never trigger the gate on their own.
IGNORED = re.compile(r"(skills\.registry\.json|\.stamp$|/latest\.json$|trigger-routes\.md$|"
                     r"/history/|_INDEX\.md$|related\.json$)")
OPT_OUT = re.compile(r"^\s*Feedback:\s*none\s*[-–—:]\s*(\S+\s+){2,}\S+", re.I | re.M)
PROMOTE_ROWS, PROMOTE_FAMILIES = 3, 2


def validate(row: dict) -> list[str]:
    errs = []
    unknown = set(row) - KEYS
    if unknown:
        errs.append(f"unknown keys {sorted(unknown)}")
    missing = REQUIRED - set(row)
    if missing:
        errs.append(f"missing keys {sorted(missing)}")
        return errs
    if row["family"] not in FAMILIES:
        errs.append(f"family {row['family']!r} not in {sorted(FAMILIES)}")
    if row["kind"] not in KINDS:
        errs.append(f"kind {row['kind']!r} not in {sorted(KINDS)}")
    words = len(str(row["lesson"]).split())
    if words < 5 or len(row["lesson"]) > 240:
        errs.append("lesson must be 5+ words and at most 240 characters")
    if not SLUG.match(str(row["key"])):
        errs.append(f"key {row['key']!r} must be a slug (a-z, 0-9, '-')")
    at = row["applies_to"]
    if not isinstance(at, list) or not at or any(a != "*" and a not in FAMILIES for a in at):
        errs.append("applies_to must be a list of families or ['*']")
    return errs


def read(path: Path = LOG) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                sys.exit(f"agent-feedback: {path.name}:{n} is not JSON ({e})")
    return rows


def cmd_brief(family: str, project: str | None, n: int, rows: list[dict]) -> str:
    fit = [r for r in rows if "*" in r["applies_to"] or family in r["applies_to"]]
    if project:
        fit = [r for r in fit if r.get("project") in (None, "", project, "workspace")]
    # Other agents' lessons first: that is the part this agent could not have learned itself.
    fit.sort(key=lambda r: (r["family"] == family, r["ts"]), reverse=False)
    others = [r for r in fit if r["family"] != family][-n:]
    own = [r for r in fit if r["family"] == family][-max(0, n - len(others)):] if n > len(others) else []
    picked = list(reversed(others)) + list(reversed(own))
    if not picked:
        return f"agent-feedback: no lessons for {family} yet. Add one before you finish."
    out = [f"Lessons for {family} from the shared log ({len(picked)} of {len(fit)}):"]
    for r in picked:
        out.append(f"- [{r['family']} · {r['ts'][:10]} · {r['kind']}] {r['lesson']} ({r['ref']})")
    out.append("Before you finish: python3 09-tools/agent-feedback.py add … (CI asks for it).")
    return "\n".join(out)


def cmd_add(a, path: Path = LOG) -> dict:
    row = {
        "ts": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "family": a.family, "surface": a.surface, "kind": a.kind, "lesson": a.lesson.strip(),
        "ref": a.ref, "applies_to": [s.strip() for s in a.applies_to.split(",")] if a.applies_to else ["*"],
        "key": a.key or re.sub(r"[^a-z0-9]+", "-", a.lesson.lower()).strip("-")[:48].rstrip("-"),
    }
    if a.project:
        row["project"] = a.project
    if a.model:
        row["model"] = a.model
    errs = validate(row)
    if errs:
        sys.exit("agent-feedback add: " + "; ".join(errs))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def gate(changed: list[str], added_rows: list[dict], messages: str) -> tuple[bool, str]:
    work = [p for p in changed if p.startswith(SUBSTANTIVE) and not IGNORED.search(p)]
    if not work:
        return True, "agent-feedback gate: no substantive paths changed"
    bad = [e for r in added_rows for e in validate(r)]
    if bad:
        return False, "agent-feedback gate: invalid lesson rows: " + "; ".join(bad)
    if added_rows:
        return True, f"agent-feedback gate: {len(added_rows)} lesson row(s) added for {len(work)} changed path(s)"
    if OPT_OUT.search(messages):
        return True, "agent-feedback gate: opted out with a reason (Feedback: none - …)"
    return False, (
        f"agent-feedback gate: {len(work)} substantive path(s) changed and no lesson was recorded.\n"
        "Add one: python3 09-tools/agent-feedback.py add --family <yours> --surface <tool> "
        "--kind <habit|fix|route|tool|pitfall|win> --lesson \"…\" --ref <PR, commit or path>\n"
        "Or, when there truly is nothing to learn, put this line in a commit message or the PR body:\n"
        "  Feedback: none - <why, in a few words>")


def cmd_gate(base: str, body_file: str | None) -> int:
    changed = git("diff", "--name-only", f"{base}...HEAD").split()
    added = []
    if LOG_REL in changed:
        for line in git("diff", "-U0", f"{base}...HEAD", "--", LOG_REL).splitlines():
            if line.startswith("+") and not line.startswith("+++") and line[1:].strip():
                try:
                    added.append(json.loads(line[1:]))
                except json.JSONDecodeError:
                    print("agent-feedback gate: an added lesson line is not JSON")
                    return 1
    messages = git("log", "--format=%B", f"{base}..HEAD")
    if body_file and Path(body_file).exists():
        messages += "\n" + Path(body_file).read_text(encoding="utf-8")
    ok, msg = gate(changed, added, messages)
    print(msg)
    return 0 if ok else 1


def promotable(rows: list[dict]) -> dict[str, dict]:
    by = defaultdict(list)
    for r in rows:
        by[r["key"]].append(r)
    out = {}
    for key, rs in by.items():
        fams = {r["family"] for r in rs}
        if len(rs) >= PROMOTE_ROWS or len(fams) >= PROMOTE_FAMILIES:
            out[key] = {"rows": len(rs), "families": sorted(fams)}
    return out


def cmd_promote(check: bool, rows: list[dict], steering: str) -> int:
    due = promotable(rows)
    # A key counts as folded in when model-steering.md names it, e.g. `<!-- lesson: key -->`.
    open_ = {k: v for k, v in due.items() if f"lesson: {k}" not in steering}
    for k, v in sorted(due.items()):
        state = "OPEN" if k in open_ else "folded"
        print(f"{state} {k}: {v['rows']} rows from {', '.join(v['families'])}")
    if open_:
        print(f"agent-feedback promote: {len(open_)} recurring lesson(s) to fold into "
              "02-shared-references/model-steering.md (add `<!-- lesson: <key> -->` beside the rule) "
              "or into a check.")
    elif not due:
        print("agent-feedback promote: no lesson recurs yet")
    return 1 if (check and open_) else 0


def self_test() -> int:
    fails = 0

    def expect(cond: bool, what: str):
        nonlocal fails
        if not cond:
            print(f"FAIL {what}")
            fails += 1

    good = {"ts": "2026-12-19T00:00:00Z", "family": "grok", "surface": "grok-build", "kind": "pitfall",
            "lesson": "Filed only open items, so built projects read 0% in Linear.",
            "ref": "PR 154", "applies_to": ["*"], "key": "tracker-progress-honesty"}
    expect(not validate(good), "a good row validates")
    expect(validate({**good, "family": "bard"}), "an unknown family is refused")
    expect(validate({**good, "lesson": "too short"}), "a short lesson is refused")
    expect(validate({**good, "extra": 1}), "an unknown key is refused")
    claude = {**good, "family": "claude", "lesson": "Batons grew past 800 words; cap the handoff at 500.",
              "key": "baton-length"}
    brief = cmd_brief("claude", None, 8, [good, claude])
    expect(brief.index("[grok") < brief.index("[claude"), "brief puts other families first")
    ok, _ = gate(["09-tools/x.py"], [], "")
    expect(not ok, "gate refuses substantive work with no lesson")
    ok, _ = gate(["09-tools/x.py"], [good], "")
    expect(ok, "gate passes with a lesson row")
    ok, _ = gate(["09-tools/x.py"], [], "Fix typo\n\nFeedback: none - typo fix only here\n")
    expect(ok, "gate passes with a reasoned opt-out")
    ok, _ = gate(["09-tools/x.py"], [], "Feedback: none\n")
    expect(not ok, "gate refuses an opt-out with no reason")
    ok, _ = gate(["README.md", "03-skills/skills.registry.json"], [], "")
    expect(ok, "gate ignores non-substantive and generated paths")
    second = {**good, "family": "gpt", "ts": "2026-12-20T00:00:00Z"}
    expect("tracker-progress-honesty" in promotable([good, second]), "two families make a key promotable")
    expect(cmd_promote(True, [good, second], "") == 1, "promote --check fails while not folded in")
    expect(cmd_promote(True, [good, second], "<!-- lesson: tracker-progress-honesty -->") == 0,
           "promote --check passes once folded in")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "log.jsonl"
        ns = argparse.Namespace(family="gemini", surface="gemini-cli", kind="win", ref="abc123",
                                lesson="A one-line plan per step made review take two minutes.",
                                applies_to="", key="", project="", model="")
        row = cmd_add(ns, p)
        expect(read(p)[0]["key"] == row["key"] and SLUG.match(row["key"]), "add writes a valid row")
    for r in read():
        errs = validate(r)
        expect(not errs, f"live log row {r.get('key')} validates: {errs}")
    total = 15 + len(read())
    print(f"agent-feedback self-test: {total - fails}/{total} passed")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("brief")
    b.add_argument("--family", required=True, choices=sorted(FAMILIES))
    b.add_argument("--project")
    b.add_argument("-n", type=int, default=8)
    ad = sub.add_parser("add")
    ad.add_argument("--family", required=True, choices=sorted(FAMILIES))
    ad.add_argument("--surface", required=True)
    ad.add_argument("--kind", required=True, choices=sorted(KINDS))
    ad.add_argument("--lesson", required=True)
    ad.add_argument("--ref", required=True)
    ad.add_argument("--project", default="")
    ad.add_argument("--applies-to", dest="applies_to", default="")
    ad.add_argument("--key", default="")
    ad.add_argument("--model", default="")
    g = sub.add_parser("gate")
    g.add_argument("--base", required=True)
    g.add_argument("--body-file")
    pr = sub.add_parser("promote")
    pr.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "brief":
        print(cmd_brief(a.family, a.project, a.n, read()))
        return 0
    if a.cmd == "add":
        row = cmd_add(a)
        print(f"added lesson {row['key']} to {LOG_REL}. Commit it with your work.")
        return 0
    if a.cmd == "gate":
        return cmd_gate(a.base, a.body_file)
    steering = STEERING.read_text(encoding="utf-8") if STEERING.exists() else ""
    return cmd_promote(a.check, read(), steering)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
