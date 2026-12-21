"""validate-links.py's intent cases: what links.resolve, links.reciprocal and
skills.foundation-link are meant to catch in skills' typed `## Related` graph."""


def skill(name, *relations):
    body = "\n".join(f"- {r}" for r in relations)
    return {f"03-skills/{name}/SKILL.md": f"---\nname: {name}\n---\n# {name}\n\n## Related\n{body}\n"}


def ws(*skills):
    files = {}
    for s in skills:
        files.update(s)
    return files


CLEAN = ws(
    skill("design-foundations", "applies-in → [[uid-color]]"),
    skill("uid-color", "foundation → [[design-foundations]]", "hub → [[lead-ui]]"),
    skill("lead-ui", "spoke → [[uid-color]]"),
)

CASES = [
    {"id": "clean", "expect": "a reciprocated graph whose spoke reaches a foundation passes",
     "files": CLEAN, "exit": 0, "shows": ["links valid — 3 skills scanned, 0 warnings"]},
    {"id": "links.resolve/dangling", "expect": "a Related link to no skill fails as dangling",
     "files": {**CLEAN, **skill("lead-ui", "spoke → [[uid-color]]", "peer → [[ghost]]")},
     "exit": 1, "shows": ["lead-ui: `peer → [[ghost]]` is dangling"]},
    {"id": "links.resolve/alias", "expect": "a link by a skill's alias resolves",
     "files": {**CLEAN,
               "03-skills/lead-ui/SKILL.md": "---\nname: lead-ui\naliases: [ui-lead]\n---\n## Related\n- spoke → [[uid-color]]\n",
               **skill("uid-color", "foundation → [[design-foundations]]", "hub → [[ui-lead]]")},
     "exit": 0, "shows": ["links valid"]},
    {"id": "links.reciprocal/one-way-hub", "expect": "a hub link with no spoke link back fails",
     "files": {**CLEAN, **skill("lead-ui")}, "exit": 1,
     "shows": ["uid-color: `hub → [[lead-ui]]` not reciprocated (lead-ui should declare `spoke → [[uid-color]]`)"]},
    {"id": "links.reciprocal/one-way-foundation", "expect": "a foundation link with no applies-in back fails",
     "files": {**CLEAN, **skill("design-foundations")}, "exit": 1,
     "shows": ["`foundation → [[design-foundations]]` not reciprocated"]},
    {"id": "links.reciprocal/peer", "expect": "a peer link must be returned",
     "files": {**CLEAN, **skill("lead-ui", "spoke → [[uid-color]]", "peer → [[design-foundations]]")},
     "exit": 1, "shows": ["lead-ui: `peer → [[design-foundations]]` not reciprocated"]},
    {"id": "links.reciprocal/encodes-into-exempt", "expect": "encodes-into is navigational and needs no return link",
     "files": {**CLEAN, **skill("lead-ui", "spoke → [[uid-color]]", "encodes-into → [[design-foundations]]")},
     "exit": 0, "shows": ["links valid"]},
    {"id": "skills.foundation-link/warns", "expect": "a design spoke with no foundation or hub link is a warning, not a failure",
     "files": ws(skill("uid-type", "peer → [[uid-grid]]"), skill("uid-grid", "peer → [[uid-type]]")),
     "exit": 0, "shows": ["uid-type: design/eng spoke reaches no foundation", "links valid — 2 skills scanned, 2 warnings"]},
    {"id": "skills.foundation-link/strict", "expect": "--strict fails on that warning",
     "files": ws(skill("uid-type", "peer → [[uid-grid]]"), skill("uid-grid", "peer → [[uid-type]]")),
     "args": ["--strict"], "exit": 1, "shows": ["link validation FAILED — 0 errors, 2 warnings"]},
    {"id": "skips-unmigrated", "expect": "a skill with no Related block is skipped, not failed",
     "files": {**CLEAN, "03-skills/old/SKILL.md": "---\nname: old\n---\n# Old\n"},
     "exit": 0, "shows": ["links valid — 4 skills scanned"]},
]

# Every fixture needs the shared link rules the checker imports (09-tools/vault_links.py).
for _case in CASES:
    if "files" in _case:
        _case["copy"] = [*_case.get("copy", []), "vault_links.py"]
