"""build-registry.py's intent cases: what chain.acyclic is meant to catch (a load chain that loops
or points at nothing), and the drift `--check` refuses."""


def skill(name, tier, hub=None, prerequisites=(), triggers=("colour",), governed_by=()):
    lines = [f"name: {name}", f"tier: {tier}"]
    if hub:
        lines.append(f"hub: {hub}")
    lines.append(f"prerequisites: [{', '.join(prerequisites)}]")
    lines.append(f"triggers: [{', '.join(triggers)}]")
    if governed_by:
        lines.append(f"governed_by: [{', '.join(governed_by)}]")
    fm = "\n".join(lines)
    return {f"03-skills/{name}/SKILL.md": f"---\n{fm}\n---\n# {name}\n"}


GRAPH = {
    **skill("design-foundations", "foundation", triggers=("design",)),
    **skill("lead-ui", "hub", prerequisites=("design-foundations",), triggers=("ui",)),
    **skill("uid-color", "spoke", hub="lead-ui", triggers=("palette",)),
}

BUILD = [[]]  # the plain run writes 03-skills/skills.registry.json first

CASES = [
    {"id": "clean", "expect": "an acyclic graph builds and --check finds the registry current",
     "files": GRAPH, "before": BUILD, "args": ["--check"], "exit": 0,
     "shows": ["registry up to date — 3 skills"]},
    {"id": "chain.acyclic/prerequisite-cycle", "expect": "two skills that each load the other first fail as a cycle",
     "files": {**GRAPH, **skill("design-foundations", "foundation", prerequisites=("lead-ui",), triggers=("design",))},
     "args": ["--check"], "exit": 1,
     "shows": ["REGISTRY BUILD FAILED", "dependency cycle: design-foundations -> lead-ui -> design-foundations"]},
    {"id": "chain.acyclic/hub-edge-cycle", "expect": "a hub that needs its own spoke first is a cycle through the implicit spoke→hub edge",
     "files": {**GRAPH, **skill("lead-ui", "hub", prerequisites=("design-foundations", "uid-color"), triggers=("ui",))},
     "args": ["--check"], "exit": 1, "shows": ["dependency cycle: lead-ui -> uid-color -> lead-ui"]},
    {"id": "chain.acyclic/self-loop", "expect": "a skill that is its own prerequisite is a cycle",
     "files": {**GRAPH, **skill("uid-color", "spoke", hub="lead-ui", prerequisites=("uid-color",), triggers=("palette",))},
     "args": ["--check"], "exit": 1, "shows": ["dependency cycle: uid-color -> uid-color"]},
    {"id": "chain.acyclic/dangling-prerequisite", "expect": "a load-before edge to no skill fails",
     "files": {**GRAPH, **skill("uid-color", "spoke", hub="lead-ui", prerequisites=("found-color",), triggers=("palette",))},
     "args": ["--check"], "exit": 1, "shows": ["uid-color: prerequisite/hub 'found-color' does not exist"]},
    {"id": "chain.acyclic/dangling-hub", "expect": "a spoke whose hub doesn't exist fails",
     "files": {**GRAPH, **skill("uid-color", "spoke", hub="lead-colour", triggers=("palette",))},
     "args": ["--check"], "exit": 1, "shows": ["uid-color: prerequisite/hub 'lead-colour' does not exist"]},
    {"id": "governed-by-dangling", "expect": "a governed_by lens that doesn't exist fails",
     "files": {**GRAPH, **skill("uid-color", "spoke", hub="lead-ui", triggers=("palette",), governed_by=("qa",))},
     "args": ["--check"], "exit": 1, "shows": ["uid-color: governed_by 'qa' does not exist"]},
    {"id": "hub-without-triggers", "expect": "a hub with no triggers fails (the router can't reach it)",
     "files": {**GRAPH, **skill("lead-ui", "hub", prerequisites=("design-foundations",), triggers=())},
     "args": ["--check"], "exit": 1, "shows": ["lead-ui: hub missing `triggers` (Layer-0 invisible)"]},
    {"id": "drift", "expect": "--check fails when a skill changed after the registry was built",
     "files": GRAPH, "before": BUILD,
     "then": skill("uid-color", "spoke", hub="lead-ui", triggers=("palette", "swatch")),
     "args": ["--check"], "exit": 1, "shows": ["skills.registry.json is out of date"]},
    {"id": "missing-registry", "expect": "--check fails when no registry was ever built",
     "files": GRAPH, "args": ["--check"], "exit": 1, "shows": ["skills.registry.json is out of date"]},
]
