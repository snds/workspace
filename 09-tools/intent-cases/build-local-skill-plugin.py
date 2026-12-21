"""build-local-skill-plugin.py's intent cases: what generated.untouched is meant to catch — a
generated skill wrapper edited by hand, missing, or a hand-made entry beside them (`--check`)."""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "_blsp_for_cases", Path(__file__).resolve().parent.parent / "build-local-skill-plugin.py")
_tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_tool)
WORKFLOWS = _tool.WORKFLOWS  # whatever the tool generates today; the cases hold for each of them
FIRST = WORKFLOWS[0]

HOMES = {f"03-skills/{n}/SKILL.md": f"---\nname: {n}\ndescription: The {n} workflow, in full.\n---\n# {n}\n"
         for n in WORKFLOWS}
WRAP = [["--wrappers"]]
KEEP = r"✗|drift\(s\)"  # the clean line counts workflows; a new workflow isn't a change of intent
COPY = ["agent_plugin.py"]  # --check also builds the Agent Plugins package with this engine

CASES = [
    {"id": "clean", "expect": "freshly generated wrappers match their 03-skills homes",
     "files": HOMES, "copy": COPY, "before": WRAP, "args": ["--check"], "exit": 0, "keep": KEEP, "shows": ["OK skill wrappers"]},
    {"id": "generated.untouched/hand-edit", "expect": "a generated wrapper edited by hand is drift",
     "files": HOMES, "copy": COPY, "before": WRAP,
     "then": {f".claude/skills/{FIRST}/SKILL.md": f"---\nname: {FIRST}\n---\nMy own version.\n"},
     "args": ["--check"], "exit": 1, "keep": KEEP,
     "shows": [f".claude/skills/{FIRST}/SKILL.md: hand-made SKILL.md"]},
    {"id": "generated.untouched/stale-render", "expect": "a wrapper left behind after its home's description changed is drift",
     "files": HOMES, "copy": COPY, "before": WRAP,
     "then": {f"03-skills/{FIRST}/SKILL.md": f"---\nname: {FIRST}\ndescription: Says something new now.\n---\n# {FIRST}\n"},
     "args": ["--check"], "exit": 1, "keep": KEEP,
     "shows": [f".claude/skills/{FIRST}/SKILL.md: drifted from 03-skills/{FIRST}/SKILL.md", "2 drift(s)"]},
    {"id": "generated.untouched/missing", "expect": "a workflow with no generated wrapper is drift",
     "files": HOMES, "copy": COPY, "before": WRAP, "then": {f".agents/skills/{FIRST}/SKILL.md": None},
     "args": ["--check"], "exit": 1, "keep": KEEP,
     "shows": [f".agents/skills/{FIRST}/SKILL.md: missing generated wrapper"]},
    {"id": "generated.untouched/hand-made-entry", "expect": "a hand-made skill folder beside the wrappers fails unless allowlisted",
     "files": HOMES, "copy": COPY, "before": WRAP, "then": {".claude/skills/mine/SKILL.md": "---\nname: mine\n---\n# Mine\n"},
     "args": ["--check"], "exit": 1, "keep": KEEP, "shows": [".claude/skills/mine/SKILL.md: hand-made SKILL.md"]},
    {"id": "generated.untouched/allowlisted", "expect": "the same entry passes when the allowlist gives a reason",
     "files": HOMES, "copy": COPY, "before": WRAP,
     "then": {".claude/skills/mine/SKILL.md": "---\nname: mine\n---\n# Mine\n",
              "02-shared-references/skill-wrapper-allowlist.json":
              '{"entries": [{"path": ".claude/skills/mine", "reason": "a host-only helper"}]}\n'},
     "args": ["--check"], "exit": 0, "keep": KEEP, "shows": ["OK skill wrappers"]},
    {"id": "generated.untouched/allowlist-needs-reason", "expect": "an allowlist entry with no reason fails",
     "files": HOMES, "copy": COPY, "before": WRAP,
     "then": {".claude/skills/mine/SKILL.md": "---\nname: mine\n---\n# Mine\n",
              "02-shared-references/skill-wrapper-allowlist.json":
              '{"entries": [{"path": ".claude/skills/mine", "reason": ""}]}\n'},
     "args": ["--check"], "exit": 1, "keep": KEEP, "shows": [".claude/skills/mine needs a reason"]},
    {"id": "generated.untouched/files-beside", "expect": "an extra file beside a generated wrapper fails",
     "files": HOMES, "copy": COPY, "before": WRAP, "then": {f".claude/skills/{FIRST}/notes.md": "extra\n"},
     "args": ["--check"], "exit": 1, "keep": KEEP,
     "shows": [f".claude/skills/{FIRST}: files beside a generated wrapper"]},
    {"id": "generated.untouched/missing-home", "expect": "a workflow with no 03-skills home fails",
     "files": {k: v for k, v in HOMES.items() if not k.startswith(f"03-skills/{FIRST}/")}, "copy": COPY,
     "args": ["--check"], "exit": 1, "keep": r"needs its 03-skills home",
     "shows": [f"03-skills/{FIRST}/SKILL.md: missing (a workflow needs its 03-skills home)"]},
]
