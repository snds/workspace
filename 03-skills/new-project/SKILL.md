---
name: new-project
description: >
  Scaffolds a new project under 07-projects/ with SESSION-STATE.md, README, and standard folder
  shape. Registers it in project-context.md and _PROJECTS.md MOC. Invoked as /new-project or
  "scaffold new project" / "start a new project".
aliases: [new-project]
triggers: ["/new-project", "scaffold new project", "scaffold a new project", "start a new project"]
tier: cross-cutting
domain: workspace
related: [session-end, workspace-bootstrap, project-doc-pack, design-harness]
surfaces: ["*"]
spec_version: "2.0"
---

# /new-project — Scaffold a new project

> Canonical home for every surface. The `.claude/skills/new-project/` and `.agents/skills/new-project/` copies (and the snds plugin's) are generated pointer wrappers (`09-tools/build-local-skill-plugin.py`); edit this file, never a wrapper.

Creates `07-projects/NN-name/` with the standard shape, seeds it with
SESSION-STATE from the template, adds the intent block and the project page,
starts the doc pack when the work will be built, wires the design harness when
people will see screens, adds the project to project-context.md, and updates
the MOC. Stage names: `02-shared-references/project-stages.md`.

## Trigger phrases

`/new-project`, "scaffold new project", "start a new project",
"add project {name}".

## Protocol

### Step 1 — Collect inputs

Ask Sean (or accept as arguments):
- **Project name** (short, hyphenated: `data-table-audit`, not "Data Table Audit")
- **One-line summary**
- **Initial status** (default: `Planning`)
- **Trigger words** (optional — for the Layer-0 prompt router to route to this project)
- **Associated frameworks** (default: all eleven — can narrow later)

### Step 2 — Resolve next NN

```bash
ls 07-projects/ | grep -E '^[0-9]{2}-' | sort | tail -1
```

Parse the highest `NN`, increment. If `07-projects/` is empty, start at `00`.

### Step 3 — Create folder and files

```
07-projects/{NN}-{name}/
├── README.md                    # short project overview, including Project intent
├── SESSION-STATE.md             # operational state (from template)
├── project-page.md              # stage, next step, parts, and links
└── notes/                       # freeform notes folder (Obsidian-friendly)
```

Seed `SESSION-STATE.md` from `01-frameworks/_session-state-template.md`. Its older history will
later move to `history/YYYY-MM.md` beside it (D98, 12 KB limit). If you allowlist the project in
`.gitignore` file by file (as 12-MCS and 13-legion are), allowlist `history/` with the baton.
Seed `README.md` from `00-bootstrap/templates/project-readme.md`. Keep `lifecycle: discover`
unless Sean names a later lifecycle. Fill the `## Project intent` block from
`00-bootstrap/templates/project-intent.md`. If a code repo already exists, frame
`PROJECT.md` with `python3 09-tools/intent-run.py init --frame --repo <path>` and leave one
line on the README: `Project intent: <owner>/<repo>:PROJECT.md`. An employer repo gets the
`--neutral` render by branch and pull request only.

Copy `00-bootstrap/templates/project-page.md` to `project-page.md`. Set the stage to Frame
unless the page names a later stage and the reason. If the folder has no Linear project,
write that. Do not create a Linear project.

A new folder stays untracked until it is allowlisted in `.gitignore`. Allowlist it only after
a check that the folder holds no only-copy code and no customer data.

### Step 3b — Doc pack, when the work will be built

Ask whether this project will be built: code, a shipped page, or a plan an agent must follow.
If it will not, write that on the project page and skip this step.

If it will, pick `kind` and `flags` with Sean from `02-shared-references/doc-pack-standard.md`.
Then run `python3 09-tools/project-docs-check.py init <dir> --kind <kind> --flags <a,b>`.
Init never overwrites. Use the vault folder when the project has no code repo yet. Use the
code repo when the plan lives there, and point the vault README at that repo. An in-flight
project uses `adopt`, not `init`. Employer repos get the pack by branch and pull request only.
`init` refuses an employer remote unless that flow sets `--allow-employer`.

### Step 3c — Design harness, when people will see screens

Ask whether people will see screens. If they will not, write that on the project page and
skip this step.

If they will, wire the folder that holds the screens:
`python3 09-tools/design-harness.py wire <project> --write`, then
`python3 09-tools/design-harness.py context <project> --write`. Fill the context digest and
end every claim with its source. A vault-only project wires the vault folder. A project whose
screens live in a code repo wires that repo, and the vault page links to it. An employer or
unknown profile writes no `design/` skeleton and no committed tool config. Do not sign a
baseline or a sign-off. A person does that. Enforcement stays warn-only until the date in
`02-shared-references/design-harness/design-harness.json`.

### Step 4 — Register in project-context.md

Append a new entry under `## Active Projects` in `06-context/project-context.md`:

```markdown
### {Project Name}
**Status:** {initial status}
**Summary:** {one-line summary}
**Folder:** `07-projects/{NN}-{name}/`
**Triggers:** {trigger words, comma-separated} (or _none_)
**Next:** [Captured per SESSION-STATE when project resumes.]
```

Preserve alphabetical or numeric order as it exists.

### Step 5 — Register in _PROJECTS.md MOC

Add a row to the Dataview table in `_PROJECTS.md` — actually, Dataview queries
auto-populate from frontmatter, so no manual edit needed. Just confirm the
new `README.md` has the right frontmatter for the query to pick it up:

```yaml
---
title: {Project Name}
type: project
status: {initial status}
lifecycle: discover
triggers: [trigger1, trigger2]
frameworks: [aesthetic-lens, ui-ux-operational, ...]
---
```

### Step 6 — Register trigger words (if any)

If trigger words were provided, add them to `routes` in
`02-shared-references/trigger-routes.json` (every surface's Layer-0 matcher, the Claude dispatcher
included, reads it through `09-tools/prompt_route.py`), then run
`python3 09-tools/build-trigger-routes.py`. Add a positive case to
`02-shared-references/skill-routing-cases.jsonl` and run `python3 09-tools/evaluate-skill-routing.py`.
Otherwise skip.

### Step 7 — Confirm

```
✓ Created 07-projects/{NN}-{name}/
✓ Intent block written, or README points at PROJECT.md
✓ Project page written, stage Frame unless a later stage has a written reason
{✓ Doc pack started | (not a build project)}
{✓ Design harness wired | (no screens yet)}
✓ Added to project-context.md
✓ Registered in _PROJECTS.md MOC
{✓ Registered trigger words: {...} | (no triggers)}
{✓ Allowlisted in .gitignore | (left local until the no-code and no-customer-data check)}
```

The session-end commit will pick up all changes. No manual commit here.

## Related
- peer ↔ [[session-end]]
- peer ↔ [[project-doc-pack]]
- peer ↔ [[design-harness]]
