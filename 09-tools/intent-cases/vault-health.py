"""vault-health.py's intent cases: what freshness.stale and links.resolve (typed `relations:`
edges) are meant to catch in the knowledge, memory and shared-reference notes."""

LINKED = {
    "AGENTS.md": "# Contract\n\nSee [[decision-a]] and [[insight-b]].\n",
    "06-context/memory/decision-a.md": "---\ntype: decision\nrelations:\n  builds-on: [[insight-b]]\n---\n# Decision A\n",
    "08-knowledge/insight-b.md": "---\ntype: insight\n---\n# Insight B\n\nBack to [[decision-a]].\n",
}

# Lines that name what was found, never the age in months (it grows every month).
KEEP = r"✗|⚠|·[^~]*$|health clean|health report"

CASES = [
    {"id": "clean", "expect": "linked notes with resolving relations and no stale claims pass clean",
     "files": LINKED, "exit": 0, "keep": KEEP,
     "shows": ["✓ health clean: 0 error(s), 0 warning(s) across 2 scoped note(s)."]},
    {"id": "links.resolve/dangling-relation", "expect": "a relations: edge to a missing note is an error",
     "files": {**LINKED, "06-context/memory/decision-a.md":
               "---\nrelations:\n  builds-on: [[insight-b]]\n  refutes: [[gone-note]]\n---\n# A\n"},
     "exit": 1, "keep": KEEP,
     "shows": ["✗ 1 dangling typed edge(s)", "06-context/memory/decision-a.md → [[gone-note]]"]},
    {"id": "links.resolve/skill-target", "expect": "a relations: edge to a skill resolves by its folder name",
     "files": {**LINKED, "03-skills/lead-x/SKILL.md": "---\nname: lead-x\n---\n# X\n",
               "06-context/memory/decision-a.md": "---\nrelations:\n  governed-by: [[lead-x]]\n---\n# A\n"},
     "exit": 0, "keep": KEEP, "shows": ["✓ no dangling typed edges."]},
    {"id": "freshness.stale/tag", "expect": "a note tagged #stale is a warning",
     "files": {**LINKED, "08-knowledge/insight-b.md": "# Insight B #stale\n\n[[decision-a]]\n"},
     "exit": 0, "keep": KEEP, "shows": ["⚠ 1 note(s) tagged #stale", "health report: 0 error(s), 1 warning(s)"]},
    {"id": "freshness.stale/dated", "expect": "an old `as of` date is shown, never a warning: age alone doesn't make knowledge stale",
     "files": {**LINKED, "08-knowledge/insight-b.md": "# Insight B\n\nAs of 2001-01 this held.\n\n[[decision-a]]\n"},
     "exit": 0, "keep": KEEP + r"|ℹ", "shows": ["ℹ 1 note(s) carry an `as of` date", "✓ health clean: 0 error(s), 0 warning(s)"]},
    {"id": "freshness.stale/strict", "expect": "--strict fails on a stale warning",
     "files": {**LINKED, "08-knowledge/insight-b.md": "# Insight B #stale\n\n[[decision-a]]\n"},
     "args": ["--strict"], "exit": 1, "keep": KEEP, "shows": ["health report: 0 error(s), 1 warning(s)"]},
    {"id": "orphan", "expect": "a scoped note nothing links to is a warning",
     "files": {**LINKED, "08-knowledge/lonely.md": "# Lonely\n"},
     "exit": 0, "keep": KEEP, "shows": ["⚠ 1 orphan note(s)", "08-knowledge/lonely.md"]},
    {"id": "exempt-index", "expect": "index and template files are never stale or orphans",
     "files": {**LINKED, "08-knowledge/_INDEX.md": "# Index #stale\n"},
     "exit": 0, "keep": KEEP, "shows": ["✓ health clean"]},
]

# Every fixture needs the shared link rules the checker imports (09-tools/vault_links.py).
for _case in CASES:
    if "files" in _case:
        _case["copy"] = [*_case.get("copy", []), "vault_links.py"]
