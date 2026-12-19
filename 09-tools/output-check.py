#!/usr/bin/env python3
"""output-check.py — hold every agent's written output to one shape.

The contract is 02-shared-references/output-contract.md. This tool:

  lint <file|-> --shape S   check a markdown output against shape S (answer, plan,
                            report, status, handoff). Exit 1 when a flag fires.
  render                    copy the contract's core block into each agent's own
                            rule file (Grok, Cursor, Windsurf).
  check-rules               exit 1 when a rendered rule file has drifted.
  --self-test               run the built-in fixtures.

Stdlib only. Deterministic. It checks shape and length, never whether content is right.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "02-shared-references" / "output-contract.md"
START, END = "<!-- output-core:start -->", "<!-- output-core:end -->"

CAPS = {"answer": 250, "plan": 400, "status": 300, "handoff": 500, "report": 1200}
LEAD_MAX_WORDS = 40
STEP_MAX, STEP_MAX_WORDS = 7, 30
TABLE_MAX_COLS = 4
SENTENCE_AVG_MAX = 25

PREAMBLE = re.compile(
    r"^(great|sure|certainly|absolutely|of course|okay|ok|here is|here's|here are|"
    r"this document|in this document|this report|let me|i'll|i will|i've|"
    r"below is|below you|the following|overview|introduction)\b",
    re.I,
)
HYPE = re.compile(
    r"\b(comprehensive|robust|seamless(ly)?|leverag(e|es|ing)|cutting-edge|game-?changing|"
    r"delve|holistic|synerg(y|ies)|world-class|revolutionary|best-in-class|supercharge)\b",
    re.I,
)
RECAP = re.compile(r"^(#+\s*)?(\*\*)?(in summary|in conclusion|to summarize|summary of changes|tl;?dr)\b", re.I)

# Required parts per shape: (flag label, regex searched per line, case-insensitive).
REQUIRED = {
    "report": [("Keep", r"^(#+\s*|\*\*)?keep\b"), ("Fix", r"^(#+\s*|\*\*)?fix\b"),
               ("Drop", r"^(#+\s*|\*\*)?drop\b"), ("Next", r"^(#+\s*|\*\*)?next\b")],
    "status": [("Done", r"^(\*\*)?done\b"), ("Next", r"^(\*\*)?next\b"),
               ("Waiting on", r"^(\*\*)?waiting on\b")],
    "handoff": [("Next action", r"^(\W*)?next action\b")],
}


def strip(text: str) -> list[str]:
    """Drop frontmatter, fenced code, and HTML comments; return the remaining lines."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    out, fenced = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            out.append(line)
    return out


def words(s: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][\w'’.-]*", s))


def lint(text: str, shape: str) -> list[tuple[str, str]]:
    lines = strip(text)
    body = [l for l in lines if l.strip()]
    flags: list[tuple[str, str]] = []
    if not body:
        return [("lead", "empty output")]

    # The lead: first non-heading line must answer, not warm up.
    lead = next((l for l in body if not l.lstrip().startswith("#")), body[0]).strip()
    lead_plain = re.sub(r"[*_`>]", "", lead).strip()
    if PREAMBLE.match(lead_plain):
        flags.append(("lead", f"first line is preamble: {lead_plain[:60]!r}"))
    if words(lead_plain) > LEAD_MAX_WORDS:
        flags.append(("lead", f"first line is {words(lead_plain)} words (max {LEAD_MAX_WORDS})"))

    total = sum(words(l) for l in body)
    if total > CAPS[shape]:
        flags.append(("length", f"{total} words (cap for {shape} is {CAPS[shape]})"))

    for l in body:
        if re.match(r"^#{3,}\s", l):
            flags.append(("depth", f"third heading level: {l.strip()[:60]!r}"))
            break
    for l in body:
        if re.match(r"^( {2,}|\t+)([-*+]|\d+[.)])\s", l):
            flags.append(("depth", f"nested list item: {l.strip()[:60]!r}"))
            break

    for l in body:
        if l.lstrip().startswith("|"):
            cols = len([c for c in l.strip().strip("|").split("|")])
            if cols > TABLE_MAX_COLS:
                flags.append(("table", f"table has {cols} columns (max {TABLE_MAX_COLS})"))
                break

    if shape == "plan":
        steps = [l for l in body if re.match(r"^\d+[.)]\s", l)]
        if not steps:
            flags.append(("sections", "plan has no numbered steps"))
        if len(steps) > STEP_MAX:
            flags.append(("steps", f"{len(steps)} steps (max {STEP_MAX}); split into phases"))
        for s in steps:
            if words(s) > STEP_MAX_WORDS:
                flags.append(("steps", f"step over {STEP_MAX_WORDS} words: {s.strip()[:60]!r}"))
                break

    seen_at = {}
    for label, pat in REQUIRED.get(shape, []):
        idx = next((i for i, l in enumerate(body) if re.match(pat, l.strip(), re.I)), None)
        if idx is None:
            flags.append(("sections", f"{shape} is missing {label}"))
        seen_at[label] = idx
    if shape == "status" and None not in (seen_at.get("Done"), seen_at.get("Next")):
        if seen_at["Done"] > seen_at["Next"]:
            flags.append(("sections", "Done must come before Next"))

    prose = " ".join(l for l in body if not l.lstrip().startswith(("|", "#")))
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", prose) if words(s) >= 3]
    if sentences:
        avg = sum(words(s) for s in sentences) / len(sentences)
        if avg >= SENTENCE_AVG_MAX:
            flags.append(("sentences", f"sentences average {avg:.0f} words (keep under 20)"))

    hits = sorted({m.group(0).lower() for l in body for m in HYPE.finditer(l)})
    if hits:
        flags.append(("hype", "hype words: " + ", ".join(hits)))

    for l in body[-8:]:
        if RECAP.match(l.strip()):
            flags.append(("recap", f"closing recap: {l.strip()[:60]!r}"))
            break
    return flags


# ---------- rendering the core block into each agent's own rule file ----------

def core_block() -> str:
    text = CONTRACT.read_text(encoding="utf-8")
    try:
        block = text.split(START, 1)[1].split(END, 1)[0].strip()
    except IndexError:
        sys.exit(f"output-check: markers {START} … {END} not found in {CONTRACT}")
    return block


NOTE = ("_Generated by `09-tools/output-check.py render` from "
        "[output-contract.md]({rel}02-shared-references/output-contract.md); do not hand-edit. "
        "Model habits and counters: [model-steering.md]({rel}02-shared-references/model-steering.md)._")

TARGETS = {
    # Grok Build reads every *.md in .grok/rules/ (docs.grok.com, project rules).
    ".grok/rules/output.md": ("", "../../",
        "\nYou are likely Grok. Read the Grok section of `02-shared-references/model-steering.md` "
        "before you write a plan or a file. Write the shortest version that passes the check, then stop.\n"),
    # Cursor applies alwaysApply rules to every request, whatever model is picked.
    ".cursor/rules/output-contract.mdc": (
        "---\ndescription: One output shape for every model Cursor runs.\nalwaysApply: true\n---\n\n",
        "../../",
        "\nCursor can run Grok, GPT, Gemini, or Claude. Apply the section of "
        "`02-shared-references/model-steering.md` for the model that is running.\n"),
    ".windsurf/rules/output-contract.md": (
        "---\ndescription: One output shape for every model Windsurf runs.\ntrigger: always_on\n---\n\n",
        "../../",
        "\nApply the section of `02-shared-references/model-steering.md` for the model that is running.\n"),
}


def rendered(path: str) -> str:
    head, rel, tail = TARGETS[path]
    return f"{head}{core_block()}\n\n{NOTE.format(rel=rel)}\n{tail}"


def render(check: bool) -> int:
    drift = 0
    for path in TARGETS:
        p = ROOT / path
        want = rendered(path)
        have = p.read_text(encoding="utf-8") if p.exists() else None
        if have == want:
            continue
        if check:
            print(f"DRIFT {path}: run python3 09-tools/output-check.py render")
            drift += 1
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(want, encoding="utf-8")
            print(f"wrote {path}")
    if check and not drift:
        print(f"output-check rules: {len(TARGETS)} rule files match the contract")
    return 1 if drift else 0


# ---------- self-test ----------

GOOD = {
    "answer": "Use the alias token. It keeps the theme switch in one place.\n",
    "plan": ("Ship the token rename without breaking the app.\n\n"
             "1. Add the new tokens. Done when the build passes.\n"
             "2. Point components at them. Done when the snapshot diff is empty.\n"
             "3. Remove the old tokens. Done when search finds none.\n\n"
             "First thing that could break: step 2, because two themes share one alias.\n"),
    "report": ("Keep the stage map, fix the Linear setup, and drop the repeated checklists.\n\n"
               "## Keep\n- The ticket rule: it is short and plain.\n\n"
               "## Fix\n- Linear progress: done work is missing.\n\n"
               "## Drop\n- The repeated finish lines.\n\n## Next\n1. Merge the ticket rule.\n"),
    "status": ("Lockdown is about 68% built, 83 of 122 rows.\n\nDone: slices 0 to 59.\n"
               "Next: slice 60.\nWaiting on: Sean, for the signing secrets.\nSource: the checklist.\n"),
    "handoff": "Focus: the Linear fix.\nLast action: piloted three projects.\nNext action: roll out to the rest.\n",
}
BAD = [
    ("answer", "Great question! Here is a comprehensive overview of the options.\n", {"lead", "hype"}),
    ("plan", "Plan.\n\n" + "".join(f"{i}. Do thing {i}.\n" for i in range(1, 10)), {"steps"}),
    ("plan", "Plan.\n\n1. Do it.\n   - with a nested detail\n", {"depth"}),
    ("report", "Verdict: fine.\n\n## Keep\n- a\n\n### Deep\n- b\n", {"depth", "sections"}),
    ("status", "Mostly built.\n\nNext: ship.\nDone: build.\nWaiting on: nothing.\n", {"sections"}),
    ("answer", "Yes.\n\n| a | b | c | d | e |\n|---|---|---|---|---|\n", {"table"}),
    ("answer", "Yes, do it.\n\nIn summary, do it.\n", {"recap"}),
    ("answer", "word " * 300, {"length", "lead"}),
]


def self_test() -> int:
    failed = 0
    for shape, text in GOOD.items():
        got = lint(text, shape)
        if got:
            print(f"FAIL good {shape}: {got}")
            failed += 1
    for shape, text, want in BAD:
        got = {f for f, _ in lint(text, shape)}
        if not want <= got:
            print(f"FAIL bad {shape}: wanted {sorted(want)}, got {sorted(got)}")
            failed += 1
    if core_block().count("\n") < 5:
        print("FAIL core block looks empty")
        failed += 1
    total = len(GOOD) + len(BAD) + 1
    print(f"output-check self-test: {total - failed}/{total} passed")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    lp = sub.add_parser("lint", help="check one markdown output")
    lp.add_argument("file", help="path, or - for stdin")
    lp.add_argument("--shape", required=True, choices=sorted(CAPS))
    lp.add_argument("--json", action="store_true")
    sub.add_parser("render", help="write the core block into each agent's rule file")
    sub.add_parser("check-rules", help="fail when a rule file has drifted")
    # Convenience: `output-check.py FILE --shape S` means lint.
    if argv and argv[0] not in {"lint", "render", "check-rules", "-h", "--help"}:
        argv = ["lint", *argv]
    a = ap.parse_args(argv)
    if a.cmd == "render":
        return render(check=False)
    if a.cmd == "check-rules":
        return render(check=True)
    if a.cmd != "lint":
        ap.print_help()
        return 2
    text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    flags = lint(text, a.shape)
    if a.json:
        print(json.dumps({"shape": a.shape, "pass": not flags,
                          "flags": [{"flag": f, "detail": d} for f, d in flags]}, indent=2))
    else:
        for f, d in flags:
            print(f"FLAG {f}: {d}")
        print(f"{'PASS' if not flags else 'FAIL'} {a.file} as {a.shape} ({len(flags)} flags)")
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
