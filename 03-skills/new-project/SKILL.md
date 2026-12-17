---
name: new-project
description: >
  Scaffolds a new project under 07-projects/ with SESSION-STATE.md, README, and the intent
  block. For build work it also starts the doc pack and the design harness wiring. Registers
  it in project-context.md and _PROJECTS.md MOC. Invoked as /new-project or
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
SESSION-STATE from the template, writes the intent block, and for build work
starts the doc pack and the design harness wiring. Then it adds the project
to project-context.md. The Projects page picks the README up from frontmatter.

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
- **Build work?** Yes when the project will make software, a screen, or a design system. No for a vault note, a course, or research with nothing to build.
- **Kind and flags**, only when build work is yes. Kind is one of `app`, `service`, `library`, `tool`, `plugin`, `game`, `content`, `research`. Flags come from `02-shared-references/doc-pack-standard.md`.
- **Code repo**, if one already exists. Resolve the checkout on this machine. Do not hardcode a home path.

### Step 2 — Resolve next NN

```bash
ls 07-projects/ | grep -E '^[0-9]{2}-' | sort | tail -1
```

Parse the highest `NN`, increment. If `07-projects/` is empty, start at `00`.

### Step 3 — Create folder and files

```
07-projects/{NN}-{name}/
├── README.md                    # short project overview
├── SESSION-STATE.md             # operational state (from template)
└── notes/                       # freeform notes folder (Obsidian-friendly)
```

Seed `SESSION-STATE.md` from `01-frameworks/_session-state-template.md`. Its older history will
later move to `history/YYYY-MM.md` beside it (D98, 12 KB limit). If you allowlist the project in
`.gitignore` file by file (as 12-MCS and 13-legion are), allowlist `history/` with the baton.
Seed `README.md` from `00-bootstrap/templates/project-readme.md`. Replace the Templater
fields with the folder name and today's date. Keep `lifecycle: discover`. Fill the summary,
status, trigger words, framework refs, and the link back to the project-context.md entry.

### Step 3a — Create the intent block

Every new project gets intent.

- **Vault-only project (no code repo yet).** Keep the README `## Project intent` block from the
  template. Fill Problem and audience, Knowns and unknowns, and Out of scope and later from what
  Sean said. Ask for any line you cannot fill. Leave `lifecycle: discover`. Lint later with
  `python3 09-tools/intent-run.py lint --all`.
- **Code repo already exists.** Run
  `python3 09-tools/intent-run.py init --frame --repo <checkout>`.
  Fill `PROJECT.md`. Put one line on the vault README:
  `Project intent: <owner>/<repo>:PROJECT.md`.
  Do not run `--frame` on the workspace root. Do not write `PROJECT.md` into the vault folder
  when the README already holds the intent block.

Employer repo: `init --frame` writes only when the checkout is positively personal. Otherwise it
prints the neutral render for a branch and a pull request. Do not paste employer ticket text into
the vault.

### Step 3b — Build work: doc pack and design harness

Skip this step when build work is no.

Run these in the code repo when it exists. Otherwise run them in `07-projects/{NN}-{name}/`.

Doc pack, using the existing start tool. Init never overwrites:

```bash
python3 09-tools/project-docs-check.py init <dir> --kind <kind> --flags <a,b>
```

Design harness wiring, using the existing start tool:

```bash
python3 09-tools/design-harness.py wire <dir> --write
```

On a personal checkout that writes `.design-harness.json` and, when `design/` is missing, copies
the harness templates. Fill the example content later. Do not treat the copied examples as
finished design.

If the checkout is an employer repo, stop and follow that repo's profile. Do not pass
`--allow-employer` from this start path.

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
✓ Intent block in README, or PROJECT.md in the code repo
{✓ Doc pack started | (not build work)}
{✓ Design harness wired | (not build work)}
✓ Added to project-context.md
✓ Registered in _PROJECTS.md MOC
{✓ Registered trigger words: {...} | (no triggers)}
```

The session-end commit will pick up all changes. No manual commit here.

## Related
- peer ↔ [[session-end]]
- peer ↔ [[project-doc-pack]]
- peer ↔ [[design-harness]]
