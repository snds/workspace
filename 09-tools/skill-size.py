#!/usr/bin/env python3
"""skill-size.py — flag oversized skills, check reference pointers, and move picked sections.

Sean, 2026-12-21: long skills should move lookup material into reference files without losing
any function. The flags and pointer checks are mechanical. Deciding what counts as reference
material (and not a rule, step or gate) is an agent's proposal that Sean accepts; the move itself
is mechanical again. Spec: 02-shared-references/skill-lifecycle.md → "Long skills".

  skill-size.py check [--json]        size flags (advisory) and pointer checks (broken = exit 1)
  skill-size.py show <skill>          one skill: lines, code-and-table share, headings by size
  skill-size.py move --proposal ID [--dry-run]
                                      move the sections an accepted move-to-reference proposal
                                      names into references/, leaving a "When X, read Y" pointer
  skill-size.py --self-test

Flags (thresholds in 02-shared-references/skill-lifecycle.json → "size"):
  long         SKILL.md over max_lines (500, the Agent Skills spec's guidance)
  dense        code blocks and tables are over max_code_share (0.5) of its non-blank lines
Pointer checks:
  broken       SKILL.md names references/<file> that doesn't exist   → exit 1, except the
               known ones listed in "size.known_broken" (a ratchet: fix one, drop it from the list)
  unnamed      a file in references/ that SKILL.md never names        → flagged (advisory)

A move refuses a section that holds rule-like lines (must, never, always, do not, gate, a
numbered step) unless the proposal lists that heading under keep_rules_ok, because rules moved out
of the always-read file stop steering the agent. Every word moved is checked to land in the
reference file, so nothing is lost.

Stdlib only; Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
CONFIG_REL = "02-shared-references/skill-lifecycle.json"
LOG_REL = "06-context/skill-lifecycle-log.jsonl"
DEFAULTS = {"max_lines": 500, "max_code_share": 0.5}
REF_DIRS = ("references", "reference")
POINTER_RE = re.compile(r"(?<![\w/.-])(references?/[\w./-]+\.\w+)")  # not 02-shared-references/
RULE_RE = re.compile(r"\b(must|never|always|do not|don't|required|gate)\b|^\s*\d+\.\s", re.IGNORECASE)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def settings(root: Path) -> dict:
    try:
        cfg = json.loads((root / CONFIG_REL).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    return {**DEFAULTS, **(cfg.get("size") or {})}


def measure(text: str) -> dict:
    lines = text.splitlines()
    nonblank = code = 0
    fence = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("```") or s.startswith("~~~"):
            fence = not fence
            code += 1
            nonblank += 1
            continue
        if not s:
            continue
        nonblank += 1
        if fence or s.startswith("|"):
            code += 1
    return {"lines": len(lines), "nonblank": nonblank, "code_share": round(code / nonblank, 3) if nonblank else 0.0}


def ref_files(skill_dir: Path) -> List[str]:
    out = []
    for name in REF_DIRS:
        base = skill_dir / name
        if base.is_dir():
            out += sorted(p.relative_to(skill_dir).as_posix() for p in base.rglob("*") if p.is_file())
    return out


def scan(root: Path) -> dict:
    st = settings(root)
    rows = []
    broken: List[dict] = []
    known_broken: List[dict] = []
    unnamed: List[dict] = []
    for skill_md in sorted((root / "03-skills").glob("*/SKILL.md")):
        sd = skill_md.parent
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        m = measure(text)
        flags = []
        if m["lines"] > st["max_lines"]:
            flags.append("long")
        if m["code_share"] > st["max_code_share"] and m["lines"] > st["max_lines"] // 2:
            flags.append("dense")
        named = set(POINTER_RE.findall(text))
        known = set(st.get("known_broken") or [])
        for ptr in sorted(named):
            target = ptr.split("#")[0].rstrip(".,;:)")
            if not (sd / target).exists():
                row = {"skill": sd.name, "pointer": target}
                (known_broken if f"{sd.name}/{target}" in known else broken).append(row)
        for f in ref_files(sd):
            # Named by path (with or without its extension, as wikilinks do) or by its file name.
            if f.rsplit(".", 1)[0] not in text and Path(f).name not in text:
                unnamed.append({"skill": sd.name, "file": f})
        if flags:
            rows.append({"skill": sd.name, **m, "flags": flags})
    rows.sort(key=lambda r: -r["lines"])
    return {"settings": st, "flagged": rows, "broken": broken, "known_broken": known_broken, "unnamed": unnamed}


def cmd_check(args, root: Path) -> int:
    rep = scan(root)
    if args.json:
        print(json.dumps(rep, indent=1))
    else:
        st = rep["settings"]
        n_long = sum(1 for r in rep["flagged"] if "long" in r["flags"])
        print(f"skill-size: {n_long} skill(s) over {st['max_lines']} lines, "
              f"{len(rep['flagged']) - n_long} more mostly code and tables "
              f"(over {st['max_code_share']:.0%}); {len(rep['broken'])} new broken pointer(s), {len(rep['known_broken'])} known; "
              f"{len(rep['unnamed'])} reference file(s) SKILL.md never names")
        for r in rep["flagged"][:30]:
            print(f"  · {r['skill']}: {r['lines']} lines, {r['code_share']:.0%} code and tables [{', '.join(r['flags'])}]")
        for b in rep["broken"]:
            print(f"  ✗ {b['skill']}: SKILL.md points at {b['pointer']}, which doesn't exist")
        for b in rep["known_broken"]:
            print(f"  · {b['skill']}: points at {b['pointer']}, which doesn't exist (known; fix or drop the pointer)")
        for u in rep["unnamed"][:30]:
            print(f"  · {u['skill']}: {u['file']} is never named in SKILL.md, so no agent is told to read it")
        if rep["flagged"]:
            print("  Next: an agent proposes what moves (skill-lifecycle.py propose, kind move-to-reference); "
                  "Sean accepts; then skill-size.py move --proposal ID.")
    return 1 if rep["broken"] else 0


def sections(text: str) -> List[dict]:
    """Every heading outside code fences: {level, title, start, end} as line indexes; end is the
    next heading of the same or a higher level."""
    lines = text.splitlines(keepends=True)
    heads = []
    fence = False
    for i, ln in enumerate(lines):
        if ln.strip().startswith(("```", "~~~")):
            fence = not fence
        if fence:
            continue
        m = HEADING_RE.match(ln.rstrip("\n"))
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))
    out = []
    for n, (i, lvl, title) in enumerate(heads):
        end = len(lines)
        for j, lvl2, _ in heads[n + 1:]:
            if lvl2 <= lvl:
                end = j
                break
        out.append({"level": lvl, "title": title, "start": i, "end": end})
    return out


def cmd_show(args, root: Path) -> int:
    p = root / "03-skills" / args.skill / "SKILL.md"
    try:
        text = p.read_text(encoding="utf-8")
    except OSError:
        print(f"show: no skill {args.skill}", file=sys.stderr)
        return 2
    m = measure(text)
    print(f"{args.skill}: {m['lines']} lines, {m['code_share']:.0%} code and tables")
    lines = text.splitlines(keepends=True)
    for s in sorted(sections(text), key=lambda s: s["start"]):
        if s["level"] <= 3:
            body = "".join(lines[s["start"]:s["end"]])
            sm = measure(body)
            rules = sum(1 for ln in body.splitlines() if RULE_RE.search(ln))
            print(f"  {'  ' * (s['level'] - 1)}{s['title'][:60]} — {s['end'] - s['start']} lines, "
                  f"{sm['code_share']:.0%} code and tables, {rules} rule-like line(s)")
    return 0


def words(text: str) -> Counter:
    return Counter(re.findall(r"[0-9A-Za-z]+", text.lower()))


def plan_move(text: str, moves: List[dict], keep_rules_ok: List[str]) -> Tuple[str, Dict[str, str], List[str]]:
    """(new SKILL.md, {ref path: appended text}, errors). Sections move whole, last first so line
    indexes stay valid."""
    errors: List[str] = []
    lines = text.splitlines(keepends=True)
    found = []
    secs = sections(text)
    for mv in moves:
        hits = [s for s in secs if s["title"].strip() == str(mv.get("heading", "")).strip()]
        if len(hits) != 1:
            errors.append(f"heading {mv.get('heading')!r} found {len(hits)} times (need exactly 1)")
            continue
        to = str(mv.get("to") or "")
        if not re.match(r"^references/[\w.-]+\.md$", to):
            errors.append(f"{mv.get('heading')!r}: 'to' must be references/<name>.md")
        if not str(mv.get("when") or "").strip():
            errors.append(f"{mv.get('heading')!r}: 'when' (the condition to read it) is required")
        body = "".join(lines[hits[0]["start"]:hits[0]["end"]])
        rules = [ln.strip() for ln in body.splitlines()[1:] if RULE_RE.search(ln)]
        if rules and mv["heading"] not in keep_rules_ok:
            errors.append(f"{mv['heading']!r} holds {len(rules)} rule-like line(s), e.g. {rules[0][:80]!r}; "
                          "keep those in SKILL.md, or list the heading under keep_rules_ok")
        found.append((hits[0], mv))
    starts = sorted(found, key=lambda x: x[0]["start"])
    for (a, _), (b, _) in zip(starts, starts[1:]):
        if b["start"] < a["end"]:
            errors.append(f"sections {a['title']!r} and {b['title']!r} overlap")
    if errors:
        return text, {}, errors
    refs: Dict[str, str] = {}
    for sec, mv in sorted(found, key=lambda x: -x[0]["start"]):
        body = "".join(lines[sec["start"]:sec["end"]])
        refs[mv["to"]] = body + ("\n" if not body.endswith("\n") else "") + refs.get(mv["to"], "")
        hashes = "#" * sec["level"]
        pointer = (f"{hashes} {sec['title']}\n\nWhen {mv['when'].strip().rstrip('.')}, read "
                   f"[{mv['to']}]({mv['to']}).\n\n")
        lines[sec["start"]:sec["end"]] = [pointer]
    return "".join(lines), refs, []


def accepted_proposal(root: Path, pid: str) -> Optional[dict]:
    rows = []
    try:
        rows = [json.loads(x) for x in (root / LOG_REL).read_text(encoding="utf-8").splitlines() if x.strip()]
    except (OSError, ValueError):
        return None
    prop = next((r for r in rows if r.get("kind") == "proposal" and r.get("id") == pid), None)
    decided = [r for r in rows if r.get("kind") == "decision" and r.get("id") == pid]
    if not prop or not decided or decided[-1].get("decision") != "accepted":
        return None
    return prop


def cmd_move(args, root: Path) -> int:
    prop = accepted_proposal(root, args.proposal)
    if not prop or prop.get("type") != "move-to-reference":
        print(f"move: {args.proposal} is not an accepted move-to-reference proposal "
              "(skill-lifecycle.py inbox / decide)", file=sys.stderr)
        return 2
    skill = prop["item"]
    p = root / "03-skills" / skill / "SKILL.md"
    text = p.read_text(encoding="utf-8")
    new, refs, errors = plan_move(text, prop.get("sections") or [], prop.get("keep_rules_ok") or [])
    if errors:
        for e in errors:
            print(f"move: {e}", file=sys.stderr)
        return 1
    # No loss: every word that left SKILL.md is in a reference file.
    lost = words(text) - words(new) - sum((words(t) for t in refs.values()), Counter())
    if lost:
        print(f"move: refused, {sum(lost.values())} word(s) would be lost: {list(lost)[:8]}", file=sys.stderr)
        return 1
    before, after = measure(text)["lines"], measure(new)["lines"]
    print(f"move: {skill} {before} → {after} lines; " + ", ".join(f"{k} (+{v.count(chr(10))} lines)" for k, v in refs.items()))
    if args.dry_run:
        return 0
    for rel, body in refs.items():
        f = p.parent / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        prev = f.read_text(encoding="utf-8") if f.exists() else f"# {skill}: {Path(rel).stem.replace('-', ' ')}\n\n"
        f.write_text(prev.rstrip("\n") + "\n\n" + body, encoding="utf-8")
    p.write_text(new, encoding="utf-8")
    print("move: done. Next: python3 09-tools/nightly.py --phases rebuild, then rerun the same real tasks "
          "with the skill before and after and compare (an agent judges).")
    return 0


def self_test() -> int:
    fails = []

    def ok(name, cond, detail=""):
        print(f"{'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f" — {detail}"))
        if not cond:
            fails.append(name)

    m = measure("a\n```\nx\ny\n```\n| t |\n\nb\n")
    ok("measure counts fences and tables", m["nonblank"] == 7 and abs(m["code_share"] - 5 / 7) < 0.01, str(m))
    doc = ("# Skill\nIntro.\n## Rules\nYou must check contrast.\n## Lookup table\n| a | b |\n|---|---|\n"
           "| 1 | 2 |\n### Notes\nmore lookup\n## End\nbye\n")
    new, refs, errs = plan_move(doc, [{"heading": "Lookup table", "to": "references/lookup.md",
                                       "when": "you need the a-to-b values"}], [])
    ok("move: a lookup section moves whole, with its subsections", not errs and "### Notes" in refs["references/lookup.md"]
       and "| 1 | 2 |" not in new, str((errs, new)))
    ok("move: a pointer with its condition replaces it",
       "When you need the a-to-b values, read [references/lookup.md](references/lookup.md)." in new, new)
    ok("move: no word is lost", not (words(doc) - words(new) - words(refs["references/lookup.md"])))
    _, _, errs = plan_move(doc, [{"heading": "Rules", "to": "references/r.md", "when": "x"}], [])
    ok("move: a section with rules is refused", errs and "rule-like" in errs[0], str(errs))
    _, _, errs = plan_move(doc, [{"heading": "Rules", "to": "references/r.md", "when": "x"}], ["Rules"])
    ok("move: keep_rules_ok lets Sean's accepted move through", not errs, str(errs))
    _, _, errs = plan_move(doc, [{"heading": "Lookup table", "to": "notes.md", "when": ""}], [])
    ok("move: a target outside references/ and a missing condition are refused", len(errs) == 2, str(errs))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sd = root / "03-skills" / "s"
        (sd / "references").mkdir(parents=True)
        (sd / "references" / "named.md").write_text("x")
        (sd / "references" / "orphan.md").write_text("x")
        (sd / "SKILL.md").write_text("see references/named.md and references/gone.md, not "
                                     "02-shared-references/x.md\n" + "line\n" * 600)
        rep = scan(root)
        ok("check: a long skill is flagged", rep["flagged"] and rep["flagged"][0]["flags"] == ["long"], str(rep))
        ok("check: a pointer to a missing file is broken", rep["broken"] == [{"skill": "s", "pointer": "references/gone.md"}], str(rep))
        ok("check: an unnamed reference file is listed", rep["unnamed"] == [{"skill": "s", "file": "references/orphan.md"}], str(rep))
    print(f"skill-size self-test: {'ok' if not fails else str(len(fails)) + ' failed'}")
    return 1 if fails else 0


def main(argv: Optional[List[str]] = None) -> int:
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # `| head` ends quietly
    except (AttributeError, ValueError):
        pass  # Windows has no SIGPIPE
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(prog="skill-size.py", description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(ROOT))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("check"); s.add_argument("--json", action="store_true")
    s = sub.add_parser("show"); s.add_argument("skill")
    s = sub.add_parser("move"); s.add_argument("--proposal", required=True); s.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    return {"check": cmd_check, "show": cmd_show, "move": cmd_move}[args.cmd](args, root)


if __name__ == "__main__":
    raise SystemExit(main())
