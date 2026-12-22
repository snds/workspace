"""validate-integrity.py's intent cases: what links.resolve, lifecycle.superseded,
quality.scaffold, quality.stub-marker, skills.thin-description and skills.spec are meant to catch
in the tracked markdown."""

DESC = "Picks the colour roles a dashboard needs and checks their contrast in both themes."


def skill(name, description=DESC, body="", fm_name=None):
    return {f"03-skills/{name}/SKILL.md":
            f"---\nname: {fm_name or name}\ndescription: {description}\n---\n# {name}\n{body}\n"}


CLEAN = {
    **skill("uid-color", body="\nSee [[uid-type]] and [[contract]]."),
    **skill("uid-type", body="\nBack to [[uid-color]]."),
    "AGENTS.md": "---\naliases: [contract]\n---\n# Contract\n",
}

CASES = [
    {"id": "clean", "expect": "a tracked tree with resolving links and filled skills passes",
     "files": CLEAN, "git": True, "exit": 0, "shows": ["integrity ok — 3 markdown files scanned, 0 warnings"]},
    {"id": "links.resolve/dangling", "expect": "a wikilink to nothing tracked is an error",
     "files": {**CLEAN, **skill("uid-type", body="\nSee [[uid-grid]].")}, "git": True, "exit": 1,
     "shows": ["03-skills/uid-type/SKILL.md: dangling wikilink [[uid-grid]]"]},
    {"id": "links.resolve/untracked-path", "expect": "a path-form link resolves only to a tracked file",
     "files": {**CLEAN, **skill("uid-type", body="\nSee [[notes/local]].")}, "git": True,
     "then": {"notes/local.md": "# On this laptop only\n"}, "exit": 1,
     "shows": ["dangling wikilink [[notes/local]]"]},
    {"id": "links.resolve/table-pipe", "expect": "a link in a table escapes its alias pipe as \\| and still resolves",
     "files": {**CLEAN, **skill("uid-type", body="\n| [[uid-color\\|colour]] |")}, "git": True, "exit": 0,
     "shows": ["integrity ok"]},
    {"id": "links.resolve/body-alias", "expect": "an aliases: example in the body is not an alias",
     "files": {**CLEAN, **skill("uid-type", body="\n```yaml\naliases: [uid-grid]\n```\nSee [[uid-grid]].")},
     "git": True, "exit": 1, "shows": ["dangling wikilink [[uid-grid]]"]},
    {"id": "links.resolve/code-ignored", "expect": "a wikilink inside code is not a link",
     "files": {**CLEAN, **skill("uid-type", body="\n`[[not-a-link]]`\n\n```\n[[nor-this]]\n```")},
     "git": True, "exit": 0, "shows": ["integrity ok"]},
    {"id": "skills.spec/name-dir", "expect": "a skill whose frontmatter name isn't its folder is an error",
     "files": {**CLEAN, **skill("uid-type", fm_name="uid-typography")}, "git": True, "exit": 1,
     "shows": ["03-skills/uid-type/SKILL.md: frontmatter name `uid-typography` != dir `uid-type`"]},
    {"id": "lifecycle.superseded/live", "expect": "a superseded file outside _archive/ is a zombie",
     "files": {**CLEAN, "08-knowledge/old.md": "---\nsuperseded_by: uid-color\n---\n# Old\n"}, "git": True,
     "exit": 1, "shows": ["08-knowledge/old.md: has `superseded_by` but is not under _archive/"]},
    {"id": "lifecycle.superseded/archived", "expect": "the same file under _archive/ passes",
     "files": {**CLEAN, "_archive/old.md": "---\nsuperseded_by: uid-color\n---\n# Old\n"}, "git": True,
     "exit": 0, "shows": ["integrity ok"]},
    {"id": "quality.scaffold", "expect": "an unfilled template token in a skill is an error",
     "files": {**CLEAN, **skill("uid-type", body="\nHub: <parent-hub>")}, "git": True, "exit": 1,
     "shows": ["03-skills/uid-type/SKILL.md: unfilled scaffold token `<parent-hub>`"]},
    {"id": "quality.scaffold/template-exempt", "expect": "a template file may hold its tokens",
     "files": {**CLEAN, "03-skills/_template-skill.md": "# <Tool>\nHub: <parent-hub>\n"}, "git": True,
     "exit": 0, "shows": ["integrity ok"]},
    {"id": "quality.stub-marker", "expect": "a TODO alone on a line is a warning",
     "files": {**CLEAN, **skill("uid-type", body="\nTODO")}, "git": True, "exit": 0,
     "shows": ["03-skills/uid-type/SKILL.md: stub-marker line `TODO`", "integrity ok — 3 markdown files scanned, 1 warnings"]},
    {"id": "quality.stub-marker/prose", "expect": "TODO inside a sentence is prose, not a stub",
     "files": {**CLEAN, **skill("uid-type", body="\nNo TODO hacks in production.")}, "git": True, "exit": 0,
     "shows": ["0 warnings"]},
    {"id": "skills.thin-description", "expect": "a skill description under 40 characters is a warning",
     "files": {**CLEAN, **skill("uid-type", description="Type.")}, "git": True, "exit": 0,
     "shows": ["03-skills/uid-type/SKILL.md: thin/empty description"]},
    {"id": "skills.thin-description/block", "expect": "a block-scalar description is measured by its body",
     "files": {**CLEAN, **skill("uid-type", description=">\n  " + DESC)}, "git": True, "exit": 0,
     "shows": ["0 warnings"]},
    {"id": "strict", "expect": "--strict fails on a warning",
     "files": {**CLEAN, **skill("uid-type", body="\nTODO")}, "git": True, "args": ["--strict"], "exit": 1,
     "shows": ["integrity check FAILED — 0 errors, 1 warnings"]},
]

# Every fixture needs the shared link rules the checker imports (09-tools/vault_links.py).
for _case in CASES:
    if "files" in _case:
        _case["copy"] = [*_case.get("copy", []), "vault_links.py"]
