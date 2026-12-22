# 09-tools/

Workspace utilities. Most of `09-tools/` is gitignored (vendor + per-machine tools); the
files listed here are explicitly whitelisted in `.gitignore` because they're portable,
stdlib-only, and useful on every machine.

---

## build-registry.py

Generates `03-skills/skills.registry.json` (the routing + dependency graph) from each
`SKILL.md`'s frontmatter. Single source of truth = frontmatter. Validates the graph
(no cycles, no dangling prerequisites) and precomputes `load_chains` (foundation→hub→spoke).

```
python3 09-tools/build-registry.py            # regenerate
python3 09-tools/build-registry.py --check    # CI: fail on drift or invalid graph
```

Frontmatter contract 3.0: graph keys are read from `metadata` as `synapse.<key>` strings
(a list is comma-separated). A top-level copy of a key still reads, and wins.

## skill-spec-check.py

Every `03-skills/*/SKILL.md` passes the Agent Skills spec plus the client keys declared in
`02-shared-references/skill-client-keys.json`. Runs the reference validator (`skills-ref`,
`pip install skills-ref==0.1.1`) when it is installed, else a stdlib mirror of the same rules;
the output names the engine. CI pins and runs both.

```
python3 09-tools/skill-spec-check.py                      # auto engine
python3 09-tools/skill-spec-check.py --engine skills-ref  # exit 2 when not installed
python3 09-tools/skill-spec-check.py --self-test
```

## migrate-skill-fields.py

Moves graph keys from the top level into `metadata` as `synapse.<key>` (contract 3.0). Mechanical
and lossless: name, description and body are copied byte for byte, and each moved file is re-read
through build-registry's parser and must give the same values before it is written. Prose that
steers the agent (`migration_note`) moves into the body instead. Idempotent.

```
python3 09-tools/migrate-skill-fields.py                       # dry run
python3 09-tools/migrate-skill-fields.py --apply [--only a,b]  # write (pilot with --only)
python3 09-tools/migrate-skill-fields.py --check               # CI: fail on an unmigrated skill
```

## review-harness.py

The one review and security harness for every engineering project (framework 16, Scan in CI).
Policy lives in `02-shared-references/review-harness.json`: four free, rule-based tools (gitleaks
for secrets, zizmor for GitHub Actions workflows, opengrep with a pinned opengrep-rules commit for
SAST, security rules only and no audit rules, osv-scanner for dependencies), each pinned by version and SHA-256 digest, plus which checks
run at each trigger. Tools install into the user cache only after their digest matches; an empty or
mismatched digest refuses. Triggers: the git lanes run `run --mode staged` in workspace and personal
repos at pre-commit (a staged secret blocks [RH1]; missing tools or a broken tool allow, and CI
re-checks); `.github/actions/review-harness` runs `run --mode ci` on the change since the base in
CI; `run --mode full` scans everything on demand. `wire <repo> [--write|--check]` renders a personal
repo's thin caller workflow, pinned to a workspace commit and `actions/checkout` by full SHA (employer
and unknown repos are refused), and records the repo in `wiring.wired_repos`. `drift` is the
read-only upkeep run (invalid manifest, unpinned digest, a commit-time tool not installed here, a
wired repo pinned before the last harness change). `pin <tool>|--all [--write|--verify]` hashes the
published assets; `review-harness-pins.yml` runs `--verify` weekly. `--self-test` uses stub tools in
a temp folder. AI review is declared, not run: `agent_review` jobs say what a model should
review and return, in agent-neutral words (the validator refuses vendor names); Warpcore's task
picker chooses the agent and model, and a job never blocks a merge.

```
python3 09-tools/review-harness.py tools --install
python3 09-tools/review-harness.py wire <project checkout> --write
```

## review-refresh.py

Brings a repository up for Sean's review after a merge: a safe fast-forward pull of its main
checkout, the build steps the merge's changes call for, then the app opened (or reopened on the
new build) or the server started (or restarted). Recipes per repo live in
`02-shared-references/review-recipes.json`. `ws_hook` starts it, detached, after an agent's
`gh pr merge`; `WS_REVIEW_REFRESH=0` turns that off. A launchd timer
(`00-bootstrap/dist/review-refresh.plist`, installed with `workspace-doctor.sh --install-launchd`) runs
`--all --timed` every 5 minutes for merges made anywhere else; it acts only on new commits. For the workspace itself (`"pin": true`) a
merge that changed pinned files also moves the hook pin forward, through the pinned `pin_lib.py
agent-pin`, which still refuses unless main is clean, forward-only and green. An app entry with
`"updates": "staged"` (Synapse), once its build and sign steps succeed, copies the bundle to
`staged/<name>.app` under `~/Library/Application Support/snds/updates/<bundle_id>/` and writes
`staged.json` there: a listening app offers Restart to update, otherwise that copy is installed to
`~/Applications/<name>.app` and opened there. State and logs:
`~/.config/snds-workspace/review-refresh/`.

```
python3 09-tools/review-refresh.py --repo snds/synapse      # or --path <folder>, or --all
python3 09-tools/review-refresh.py --repo snds/synapse --dry-run
python3 09-tools/review-refresh.py --all --timed            # what the timer runs
python3 09-tools/review-refresh.py --self-test
```

## local-ci.py

Runs a repo's checks (its `.ws/checks.json`) on whichever machine you are on: a Mac, the Windows
PC or Linux. It sets a `local-ci/<os>` commit status on GitHub, and the
`.github/actions/local-ci-gate` action lets CI skip a macOS or Windows job that a machine already
passed. The personal git lane (LC1) starts it after each push. No agent is involved. Doc:
`08-knowledge/engineering/local-ci.md`.

```
python3 09-tools/local-ci.py init --repo <dir> --write     # draft the manifest
python3 09-tools/local-ci.py run --post                    # run here now, post the status
python3 09-tools/local-ci.py status                        # this machine's receipts + GitHub's statuses
python3 09-tools/local-ci.py --self-test
```

## upkeep.py

The nightly upkeep, with no agent: fold and rebuild (`nightly.py --phases fold,rebuild,commit`),
the harness, read-only `drift` runs from the tool manifests, a stale-baton scan, and a
fast-forward-only push. Problems become session-start card lines through
`~/.config/snds-workspace/telemetry/upkeep.json`. A launchd timer runs the pinned copy at 03:30
(`00-bootstrap/dist/upkeep.plist`, installed by `workspace-doctor.sh --install-launchd`). It retires
once Synapse's scheduler covers it. Doctrine: `02-shared-references/nightly-maintenance-recipe.md`.

```
python3 09-tools/upkeep.py run --no-push      # by hand, commit locally only
python3 09-tools/upkeep.py run --json
python3 09-tools/upkeep.py --self-test
```

## tracked-drift.py

Lists tracked files on main that changed or were deleted outside a commit, and names the tool
that most likely wrote each one, from `02-shared-references/tool-owned-paths.json` (path rules,
plus two hints: only the front matter changed, or a deleted link pointed into a plugin's folder).
A dirty main makes the review-refresh timer go idle without a word, so the nightly upkeep runs
this as a drift step and the session-start card names the writer. Read-only. Other branches
are skipped. A new tool that writes into the tree gets a rule in the JSON file, not code.

An `allow` entry in the rules file, written by Synapse when Sean allows an editor, lifts the at-once
flag for that editor's paths until it ends. A file left uncommitted past `grace_hours` still flags.

```
python3 09-tools/tracked-drift.py            # summary + one fix per flagged path; exit 1 if any
python3 09-tools/tracked-drift.py --json
python3 09-tools/tracked-drift.py --self-test
```

## vault_links.py

The one set of `[[link]]` rules every checker uses (validate-integrity, validate-links,
vault-health, vault-retrieve). It reads `[[target#heading|alias]]`, `[[target#^block]]`,
`![[embed]]` and a table's escaped `\|`, skips code, and resolves a path, then a name (base
name, SKILL folder, or front matter alias). `report` lists broken and ambiguous links and
headings or blocks that don't exist. Read-only; validate-integrity stays the gate.

```
python3 09-tools/vault_links.py report [--json] [--all]
python3 09-tools/vault_links.py --self-test
```

## build-maps.py

Writes the map pages' lists (`_MOC`, `_PROJECTS`, `_SKILLS`) as plain Markdown between
`<!-- map:ID … -->` and `<!-- /map:ID -->` marks, from the skill registry and each project's
front matter. They read the same on GitHub, in an editor or in Obsidian, with no plugin. No
file dates, so every device writes the same bytes. Step 7 of the nightly rebuild; the harness
runs `--check`. An unknown map ID is an error.

```
python3 09-tools/build-maps.py [--check]
python3 09-tools/build-maps.py --self-test
```

## test_items.py (+ test_item_trackers.py)

Tracks test items on any tracker or surface, and clears them when the test ends or the project goes
quiet. The ledger is `06-context/test-items.jsonl` (append-only). `sweep` needs no agent: for each
tracker in `02-shared-references/test-item-trackers.json` whose token is set, it logs marked items
nobody logged, closes out the ones gone, and retires due ones with a reversible action. Linear,
GitHub, Jira (REST) and MCP are built in; any tool with an MCP server joins through the `mcp` adapter (MCPorter,
one browser sign-in per machine), anything else through the `command` adapter. Upkeep runs it
nightly and `.github/workflows/test-items-sweep.yml` runs it daily. No keys to make: GitHub reuses
`gh auth token` on a Mac and the built-in token in Actions. Doctrine:
`02-shared-references/test-items-practice.md`.

```
python3 09-tools/test_items.py add --what "[test] …" --surface linear --where URL --remake "…"
python3 09-tools/test_items.py list --due
python3 09-tools/test_items.py sweep --dry-run
python3 09-tools/test_items.py clear t-20261221-example --how deleted
python3 09-tools/test_items.py --check && python3 09-tools/test_items.py --self-test
```

## test_item_setup.py

A device sets up the test-item sweep by itself: installs MCPorter (npm, Homebrew or winget), opens
a tracker's own sign-in page when one is missing (one click), and schedules the sweep. Session
start runs it in the background when something is missing (12 h at most; never in CI or the
cloud); the nightly run does it without a browser.

```
python3 09-tools/test_item_setup.py status
python3 09-tools/test_item_setup.py setup --dry-run
python3 09-tools/test_item_setup.py nightly        # setup --auto, then the sweep
python3 09-tools/test_item_setup.py --self-test
```

## job_runs.py

Recurring jobs on whichever device is on, on any OS, with no agent. Device identity comes from
`profile_resolve.current_device()`. Runs go into `06-context/job-runs.jsonl` (append-only), so a
device skips a job another device already covered, and the session card flags a job no device has
run in time. `schedule install` registers a wrapper with Task Scheduler (Windows), launchd (macOS)
or cron (Linux). Used by the test-item sweep; local CI records its runs here too.

```
python3 09-tools/job_runs.py status
python3 09-tools/job_runs.py schedule show --job test-items-sweep -- python3 09-tools/test_items.py sweep
python3 09-tools/job_runs.py run --job demo --every-hours 24 -- python3 -c "print('hi')"
python3 09-tools/job_runs.py --check && python3 09-tools/job_runs.py --self-test
```

## validate-links.py

Validates the typed `## Related` wikilink graph across skills: no dangling links, typed
relations reciprocal (A `foundation→`B ⟹ B `applies-in←`A), and warns when a design/eng
spoke lacks a `foundation →` link. Only inspects the canonical typed format.

```
python3 09-tools/validate-links.py            # report; exit 1 on any error
python3 09-tools/validate-links.py --strict   # also fail on warnings
```

## validate-integrity.py

Write-quality + cross-link continuity: skill `name` == dir, every `[[wikilink]]` in tracked
markdown resolves, no superseded-but-live files, no unfilled scaffold tokens. Skips `_archive/`,
templates, `session-log.md`, the bootstrap-generator tree, and vendored `copilot/` (third-party
example `[[Note Name]]` syntax, not vault notes). Does **not** skip `.claude/skills/` wrappers
or anything under `03-skills/` / `08-knowledge/`.

```
python3 09-tools/validate-integrity.py            # report; exit 1 on any error
python3 09-tools/validate-integrity.py --strict   # also fail on warnings
```

## validate-workspace.py

Governance integrity: archive provenance (every `_archive/` file has an `ARCHIVE-LOG.md`
entry) and memory-index coverage (every `06-context/memory/` entry is listed in `MEMORY.md`).

```
python3 09-tools/validate-workspace.py
```

## test-validators.py

Negative fixtures for the detectors. The live-tree validators only see a healthy
checkout; a broken detector looks green forever. This harness plants small broken
trees and asserts each checker refuses them.

```
python3 09-tools/test-validators.py
python3 09-tools/test-validators.py TestSurfaces TestWsHook     # named classes only
python3 09-tools/test-validators.py --strict-skips TestIdentity # a skip exits 3
```

`load()` takes a 09-tools stem or a repo-relative path. Exit 2 means an unknown class name.

CI: `.github/workflows/validator-fixtures.yml`. Run this after changing a
`validate-*.py` or `vault-health.py`.

## build-trigger-routes.py

Generates `02-shared-references/trigger-routes.md` from curated
`trigger-routes.json` + hub/foundation/cross-cutting triggers in the skill registry.
Claude's dispatcher loads the same JSON; Cursor and other agents read the markdown.

```
python3 09-tools/build-trigger-routes.py
python3 09-tools/build-trigger-routes.py --check
```

## build-history-index.py

Keeps each project's long-term tier linked ([decision-memory-tiers](../06-context/memory/decision-memory-tiers.md)):
writes `history/README.md` beside every baton that has a `history/` folder (a project's own, or a
scoped one deeper in it, such as `07-projects/13-legion/docs/planet-lab-independent/`), puts the
back-links in each month file, and points the baton at the index. Runs in the nightly rebuild and the
pre-commit lane (`--check`, when a baton or history file is staged).

```
python3 09-tools/build-history-index.py
python3 09-tools/build-history-index.py --check
```

## project-recall.py

One project's context in its three tiers (current, recent, long-term) plus the record (its baton's
git history), scoped batons and their `history/` included. Without words: where each tier lives and
how much is there. With words: one ranked search across all of them. Reads only the project you name.

```
python3 09-tools/project-recall.py 29-unicron
python3 09-tools/project-recall.py unicron "contrast misses" --limit 5
python3 09-tools/project-recall.py 29 "release" --tier long --json
```

## memory-mirror.py

Copies what memory helpers capture into the workspace, so a helper's store is never the only copy
([decision-memory-helpers-mirrored](../06-context/memory/decision-memory-helpers-mirrored.md)). The
helpers are declared in `02-shared-references/memory-helpers.json`, and the nightly fold phase runs it
on every device and surface. Today's one reader takes claude-mem's session summaries and saved notes
into `06-context/agent-memory/claude-mem/<project>/YYYY-MM.md`, each marked as also stored by
claude-mem. It merges and never prunes. It masks employer repo detail (the H25 rules), secrets, emails
and phone numbers, and leaves out records with a term from the machine-local held list (the table's
`deny_list`). It writes nothing until GitHub reports the repo private.

```
python3 09-tools/memory-mirror.py --dry-run
python3 09-tools/memory-mirror.py
python3 09-tools/memory-mirror.py --self-test
```

## externals.py

Installs, updates in place, runs, verifies and removes **externals**: other people's repos and packages
(MCP servers, CLIs, skill packs). The manifest `02-shared-references/externals.json` pins each one (npm
version + sha512, or a git commit). The code goes to `<projects_root>/_externals/<id>`, linked at
`.externals/<id>`. The tracked wiring (`.mcp.json`, `.cursor/mcp.json`, skill links) is written from the
manifest. Spec: [externals-spec](../02-shared-references/externals-spec.md). Writes need `--yes`; every
command takes `--json`.

```
python3 09-tools/externals.py list
python3 09-tools/externals.py install --all --yes      # on each new device
python3 09-tools/externals.py update rea --yes         # newest upstream, re-pinned
python3 09-tools/externals.py verify rea               # live parity, inside vs outside the workspace
python3 09-tools/externals.py check                    # CI: tracked wiring matches the manifest
python3 09-tools/externals.py --self-test
```

## validate-batons.py

The baton convention for every agent, with or without the workspace app (D98). Fails when the
long-term tier isn't linked (stale index, missing back-link or pointer), when a baton points to a
`history/` that isn't there, or when a tracked baton's history files are git-ignored. Warns on a baton
over 12 KB (with its biggest parts) and on one with no Live handoff. `--lossless` checks a hand-made
move against HEAD: every word still in the baton plus its month files. In the harness and CI.

```
python3 09-tools/validate-batons.py
python3 09-tools/validate-batons.py --lossless 07-projects/13-legion/SESSION-STATE.md
python3 09-tools/validate-batons.py --self-test
```

## validate-vocab.py

Check `vocab.closed` (omnigraph review, Phase 0): every project's `status:` comes from one list,
`planning`, `building`, `active`, `paused` or `archived`, so `_PROJECTS.md`'s views never drop a
project over a spelling. The list lives in the script. Every `07-projects/*/README.md` counts as a
project, and so does any other file typed `type: project`. Warn-only for now; `--strict` fails on
a warning once the count reaches zero. The summary counts each value. In CI, with its fixtures in
`fixtures/vocab_closed/`.

```
python3 09-tools/validate-vocab.py
python3 09-tools/validate-vocab.py --self-test
```

## evaluate-skill-routing.py

Adversarial Layer 0 harness. Replays curated utterances in
`02-shared-references/skill-routing-cases.jsonl` against the same word-boundary
match the dispatcher uses (curated routes + registry triggers + `_INDEX.md`
triggers). Lints stopword / too-short triggers. Not a daemon: run at session
start when the stamp is stale, after skill / trigger-routes / corpus edits,
from `/health` and `/optimize` surface 5, after skill authoring, and mid-session
with `--utterance` when a prompt mis-routes.

```
python3 09-tools/evaluate-skill-routing.py              # run corpus; write stamp on pass
python3 09-tools/evaluate-skill-routing.py --check      # CI / write-gate; no stamp write
python3 09-tools/evaluate-skill-routing.py --lint
python3 09-tools/evaluate-skill-routing.py --stale
python3 09-tools/evaluate-skill-routing.py --utterance "…"
```

Stamp: `07-projects/19-workspace-brain/reports/skill-routing-harness.stamp`.

## build-local-skill-plugin.py

Generates every non-canonical copy of a workspace skill (H20). `--wrappers` writes the tracked
pointer wrappers for the workspace workflows (`.claude/skills/`, `.agents/skills/`);
`--agent-plugin --out DIR` writes the portable package in the Agent Plugins 1.0 format
(`plugin.json`, `skills/` with spec-clean frontmatter, `mcp.json` for workspace-mcp, and
`design.snds.claude-code/` for what only the Claude copy needs); `--plugin` builds that package in a
temporary folder and has `agent_plugin.py` write the local `snds` Claude Code plugin from it
(curated hubs as `/snds:<name>` plus workflow wrappers; the only mode that touches `~/.claude`);
`--user --out DIR --root ABS_CHECKOUT` writes user-level wrappers for the installer; `--check` fails
on wrapper drift, a hand-made entry not on `02-shared-references/skill-wrapper-allowlist.json` (D15),
or a package that breaks Agent Plugins or Agent Skills rules. No arguments prints help and does nothing.

The package names this checkout by absolute path (workflow wrappers, `mcp.json`), so it is a
per-machine build, not yet a shareable starter. Frontmatter keys that Agent Skills does not allow are
left out of the copies until the skill field contract moves them into `metadata`.

```
python3 09-tools/build-local-skill-plugin.py --check
python3 09-tools/build-local-skill-plugin.py --self-test
python3 09-tools/build-local-skill-plugin.py --agent-plugin --out <dir>
```

## agent_plugin.py

The Agent Plugins format engine, with no agent in the loop. `check DIR` tests any package against
the spec version its `plugin.json` names (closed manifest fields, name rules, `mcp.json`, reverse-domain
extensions, path containment, and Agent Skills frontmatter). `claude --from DIR --out PLUGIN_DIR
[--marketplace-out DIR]` writes the Claude Code copy by rule: `.claude-plugin/plugin.json`, `skills/`
with Claude Code's own SKILL.md keys put back from the `design.snds.claude-code` extension, and
`.mcp.json` with `${PLUGIN_ROOT}` renamed to `${CLAUDE_PLUGIN_ROOT}` (skipped when the extension says
Claude Code gets its servers elsewhere). The rules are checked against the kept schemas in
`02-shared-references/agent-plugins/`. Claude Code's skill keys come from
`02-shared-references/skill-client-keys.json` once that file exists.

```
python3 09-tools/agent_plugin.py --self-test
python3 09-tools/agent_plugin.py check <dir>
python3 09-tools/agent_plugin.py claude --from <dir> --out <plugin dir> --marketplace-out <marketplace dir>
```

## check-terminology.py

Enforces recorded word rules from `06-context/memory/feedback-*.md` (currently no active
regex rules after the 2026-07-30 vendor-term correction).

## check-unattended-runner-gate.py

Hard gate for Open Engine scheduled / headless runners (harness-map #6). Idle exit 0 unless
`UNATTENDED_RUNNER=1` or `--require`; then demands `OPEN_ENGINE_TOOLS`,
`OPEN_ENGINE_DISALLOWED_TOOLS` (Bash/Edit/Write/Agent/CronCreate), and `OPEN_ENGINE_STRICT_MCP=1`.

```
python3 09-tools/check-unattended-runner-gate.py
UNATTENDED_RUNNER=1 OPEN_ENGINE_TOOLS='…' OPEN_ENGINE_DISALLOWED_TOOLS='Bash,Edit,Write,Agent,CronCreate' \
  OPEN_ENGINE_STRICT_MCP=1 python3 09-tools/check-unattended-runner-gate.py --require
```

## side-chat-handback.py

Helpers for [[side-chat-handback]]: `--status`, `--clip-from-inbox`, `--mark-consumed`, `--path`.
The agent authors `06-context/side-chat-inbox.md`; this script does clipboard + status flips.

```
python3 09-tools/side-chat-handback.py --status
python3 09-tools/side-chat-handback.py --clip-from-inbox
```

## vault-retrieve.py

Layer-1 lexical retrieval over the personal vault (FTS5). Complements Layer-0 trigger
routing when vocabulary misses. Indexes frameworks, shared references, skills,
preferences, memory, and knowledge. Returns ranked paths + short snippets (prefers
each note's `## For future agent` TL;DR). Optional one-hop expand via knowledge
`relations:` and skill `## Related`. Index is machine-local under
`.claude/state/vault-retrieve/` (already gitignored); rebuildable from git. Does
**not** index `07-projects/` or employer surfaces.

```
python3 09-tools/vault-retrieve.py "contracts first delivery"
python3 09-tools/vault-retrieve.py "session fragment" --limit 6
python3 09-tools/vault-retrieve.py --rebuild
python3 09-tools/vault-retrieve.py --check
python3 09-tools/vault-retrieve.py "token frugal" --json
python3 09-tools/vault-retrieve.py "…" --cached   # query only; no rebuild
python3 09-tools/vault-retrieve.py "…" --strict   # AND-only (dispatcher hot path)
python3 09-tools/vault-retrieve.py --eval         # golden set (exit 1 on FAIL)
```

Auto-rebuilds when the corpus fingerprint drifts (unless `--cached`). Stdlib-only (sqlite3 FTS5).
Stopwords + `--strict` keep procedural chatter from OR-matching noise.

Claude Code: SessionStart runs `--rebuild --quiet`; UserPromptSubmit uses
`--cached` (stopwords + OR min-overlap; no graph expand) when Layer 0 yields
fewer than 2 unique targets (cap 2). Cursor and other surfaces call the CLI on demand.

## vault-health.py

Epistemic-graph hygiene: stale claims, dangling `relations:` edges, orphan notes.
See the module docstring; pairs with [[vault-graph-conventions]].

## ds-source-watch.py

Fetches the curated DS / agentic source list in `02-shared-references/ds-source-watch.json`
and diffs content hashes. Report-first: never edits ontology. `--check` is the
`/optimize` probe (no network). `--fetch` updates the snapshot under
`07-projects/19-workspace-brain/reports/ds-source-watch/`. See [[ds-source-watch]].

```
python3 09-tools/ds-source-watch.py --check
python3 09-tools/ds-source-watch.py --fetch
```

## generate-display-svg.py

Emit a live HUD / schematic SVG from a JSON display grammar. Legal primitives
only (`elbow`, `bar`, `pill`, `rect`, `sweep`, `rail`, `label`, `circle`).
Refuses raster kinds, `href`/`srcset`, and image paths. Stdlib-only. Driven
by [[gd-generation-tooling]]. Example scene:
`09-tools/fixtures/display-scene.hud-example.json`.

```
python3 09-tools/generate-display-svg.py --check 09-tools/fixtures/display-scene.hud-example.json
python3 09-tools/generate-display-svg.py --emit SCENE.json -o ARTIFACT.svg
python3 09-tools/generate-display-svg.py --self-test
python3 09-tools/generate-display-svg.py --schema
```

## cursor-externalize.py

Copies Cursor-local `.canvas.tsx` files from `~/.cursor/projects/*/canvases/` into
git-tracked folders. Personal canvases land in `07-projects/…/canvases/` and are
mirrored into this checkout's live Cursor folder. Employer canvases land in that
repo's `canvases/` (never this vault); mixed-parent `flavours-` / `guided-setup-`
files move into `cpes-software/saas-plm-prototype/canvases/`. Cursor still will
not compile the git copies themselves. Run on every Cursor session-end.

```
python3 09-tools/cursor-externalize.py
python3 09-tools/cursor-externalize.py --check
python3 09-tools/cursor-externalize.py --self-test
```

`--check` exits 1 on vault drift, a missing live mirror (when that Cursor slug
exists on this machine), employer-repo drift, a company canvas still in a mixed
personal slug, **or** an unmapped named project slug. Legion, ephemeral Cursor
windows, and a missing employer checkout skip and do not fail. GitHub cannot see
`~/.cursor` (A10). Do not auto-commit employer repos.

## prune-our-branches.py

Session-end git hygiene. Deletes local (and leftover remote) branches only when
`gh` shows a **merged** PR for that head authored by `@me`, there is no open PR
on the same head, and the checkout is not ahead of `origin/<branch>`. The remote
branch goes only while its tip is still that PR's head commit (from origin, not
a fork). A name that any PR in the repo (open or closed, anyone's) targets as its
base stays (one read-only `gh pr list --base` per candidate; a failed query keeps
it), and so do the default branch, `main`, `master`, `develop` and `release/*`.
Someone else's branches, a reused name, unmerged work, and dirty leftover
worktrees stay. Squash
merges are not ancestors of `main` — the merged PR is the signal, not
`merge-base`. `/session-end` runs this with `--apply`.

```
python3 09-tools/prune-our-branches.py              # dry-run
python3 09-tools/prune-our-branches.py --apply
python3 09-tools/prune-our-branches.py --self-test
```

Vetted housekeeping script (H22): `DEFAULT_SLUGS` resolve via `where`, the default branch is fast-forward only (never reset), and each action writes one receipt to `control/receipts.jsonl`. Claude chains skip non-personal repos unless the pinned blob matches the registry.

## artifact-ingest.py

Land vendor Canvas/Artifact/HTML content that already exists outside git
(clipboard, a downloaded file, or `05-artifacts/inbox/`). Write-through is still
the contract — this is harvest. Secret-scan before write. HTML stays HTML.
Never copies employer paths. Does not overwrite (bumps `vN.N`).

```
python3 09-tools/artifact-ingest.py --from-clipboard --context ingest --descriptor notes
python3 09-tools/artifact-ingest.py --from-file PATH --project 19-workspace-brain
python3 09-tools/artifact-ingest.py --inbox
python3 09-tools/artifact-ingest.py --check
python3 09-tools/artifact-ingest.py --self-test
```

`--check` exits 1 when the drop-folder has pending files (session-end reports;
does not promote). Doctrine: [[decision-vendor-surface-artifacts]].

## intent-run.py

Portable kernel of Intent coordination: approval gate, ready waves, git
worktrees, checklist measures. Optional desktop app via `install-app` /
`open-app` / `doctor`. Doctrine: [[17-intent-coordination-operating-model]].

```
python3 09-tools/intent-run.py doctor
python3 09-tools/intent-run.py daemon            # live intentd status
python3 09-tools/intent-run.py daemon workspace.list
python3 09-tools/intent-run.py gate --spec docs/INTENT.md
python3 09-tools/intent-run.py ready --spec docs/INTENT.md
python3 09-tools/intent-run.py worktree add T1 --spec docs/INTENT.md
python3 09-tools/intent-run.py verify --spec docs/INTENT.md
python3 09-tools/intent-run.py verify --spec docs/INTENT.md --run
python3 09-tools/intent-run.py scope --branch intent/T1        # diff vs T1's writes/forbids (H9)
python3 09-tools/intent-run.py scope --check-path src/a.py     # pre-write accelerator; fails open
python3 09-tools/intent-run.py scope --set T1 --spec docs/INTENT.md   # active task (worktree add sets it)
python3 09-tools/intent-run.py install-app   # optional GUI; macOS copies Intent.app
```

H9 write scope: `intent_scope.py` is the stdlib kernel (grammar, disjoint-wave lint, active-task
pointer, per-path check) shared with the pinned `ws_hook` pre-tool step, which reports only.

Measures are printed unless `--run`. Never auto-commit. Context profile on the spec still governs landing.

Living-spec runner: status, gate, ready, worktree add, verify [--run] [--root DIR] (shlex + shell=False; automated contexts run only python3 + git-tracked 09-tools/*.py), scope-audit (task writes + @T9a, HELD, JSON selectors, unreverted auto-commits); --self-test

## intent-gate.py

Keeps a checker's original intent through its edits (Sean, 2026-10-28: a merged change is
trusted, so an "intent gate" checks that edits to any gate or checker keep the original design).
Not related to `intent-run.py`, which coordinates agents. A workspace tool that decides harness
checks carries `intent.lock.json` beside its manifest: each case its self-test plants, with its
expectation and measures, and an append-only list of amendments saying why it changed. `check`
replays the tool twice and fails on a lost catch, a gone case, a changed expectation or measure, a
dropped check, or a replay that differs from itself. `diff --base` fails a PR whose lock changes
aren't each listed in a new amendment with a reason, or whose history was rewritten.

```
python3 09-tools/intent-gate.py check
python3 09-tools/intent-gate.py write 03-skills/visual-prove-engine/vqa.tool.json --why "<reason>"
python3 09-tools/intent-gate.py diff --base origin/main
python3 09-tools/intent-gate.py --self-test
```

The checkers here in `09-tools` share a folder, so each has its own lock, `<tool>.intent.lock.json`,
and its manifest lists its `files` (Synapse hashes those, not the whole folder). Their planted
cases live in `intent-cases/<tool>.py`: small throwaway workspaces, one defect each, run against a
copy of the tool by `intent_cases.py`. `python3 09-tools/<tool>.py --intent-cases` prints them. To
add a case, add it to the tool's case file, then `write` the lock with the reason.

## skill-loadset.py

AGENTS.md `load_set` as a CLI. Utterance → matched skills, ordered `SKILL.md` paths
(foundation-first), suggestions, and the close-out command. Do not ingest the registry.

```
python3 09-tools/skill-loadset.py "dark-mode palette for this dashboard"
python3 09-tools/skill-loadset.py --json "…"
python3 09-tools/skill-loadset.py --self-test
```

Layer 0 miss injection and `CURSOR.md` / `brain.mdc` point here. `--self-test` is the CI smoke.

## close-out-dispatch.py

Named L3 for every `rigor_role: command-hub` skill. `--check` is A2 (coverage). `--run`
executes CLI detectors; SKIP classes are not verified; exit 2 is honest skip only.

```
python3 09-tools/close-out-dispatch.py --from-prompt "build this in figma" --run
python3 09-tools/close-out-dispatch.py --hub qa --run
python3 09-tools/close-out-dispatch.py --from-diff [--staged | --range A..B | --paths P...] [--run] [--fast] [--baseline REF]
python3 09-tools/close-out-dispatch.py --compliance [--range A..B]
python3 09-tools/close-out-dispatch.py --unlaned [--range A..B] [--since epoch]
python3 09-tools/close-out-dispatch.py --identity-audit [--range A..B]
python3 09-tools/close-out-dispatch.py --check
python3 09-tools/close-out-dispatch.py --self-test
```

Produce-language followthrough in `prompt_route.py` names this CLI. Close-out step 2 runs it first.

H10 (diff-computed gates): `DIFF_CLASSES` maps changed paths to classes (skills, layer0, tools, hooks,
surface-config incl. the plugin layer, identity-tables, specs, entry-points, context, references, markdown,
projects, ci, all) and each class to QUALITY_CHAIN step names from `workspace-harness.py`, so no flag is
invented here. A failing step the class owns is CHARGED (exit 1); a whole-tree validator is CHARGED only
when it names a changed path or a deleted stem, or with `--baseline REF` adds error lines REF lacks;
everything else is AMBIENT (printed, exit 0). A timeout or spent `--budget` is SKIPPED (exit 2). SENSITIVE
paths (workflows, settings, surfaces/devices/context-remotes/action-policy/vetted-scripts tables) are
flagged. `--check` also fails on a class glob missing from every workflow path filter, a chain step in no
class, and a tracked, hook, instruction or plugin path in no class. Every local `--run` appends one receipt
`{ts, surface, family, via, device, repo_slug, action_class, credential, head, classes, verdict}` (counts
and ids only) to the gitignored `.workspace/state/receipts.jsonl`; CI and employer repos never get one.
`--compliance` joins receipts with the `Workspace-Lane` commit trailers per surface (Codex's transcript
column is an honest SKIP). CI: `.github/workflows/gate-selection.yml` (filters, schedule, dispatch,
unlaned count, identity audit).

## validate-layer0-schema.py

Refuse malformed `trigger-routes.json`, `knowledge-hints.json`, and routing-case JSONL.
Malformed Layer 0 currently fail-opens to `{}`. Schemas:
`02-shared-references/schemas/`.

```
python3 09-tools/validate-layer0-schema.py --check
```

## session-status.py

Portable session-start card (notices + last session + pending count + every
`07-projects/*/SESSION-STATE.md` + git). Same shape Claude Code already rendered.
Hooks inject stdout; any agent can emit it on a new session.

```
python3 09-tools/session-status.py
python3 09-tools/session-status.py --surface Cursor --via cursor-hook/startup
python3 09-tools/session-status.py --json
python3 09-tools/session-status.py --check
```

In a cloud or unknown container the first notice is the cloud line: what the harness still needs there and who may fix it (`00-bootstrap/cloud/cloud_ready.py` owns the wording; a declared device and a ready container get no line). It is the trigger that sends any agent to [00-bootstrap/cloud/README.md](../00-bootstrap/cloud/README.md).

Session-start card; one conditional `CI:` line (H10) shows the latest origin/main check-run conclusion, read anonymously from api.github.com (3 s, silent on failure, no credential; `WS_CARD_OFFLINE=1` skips it; `--check` never reads the network) and the unlaned-commit count since the lane epoch; --family auto|claude|cursor|codex (Claude shows only personal-* projects: centric-* ones collapse to one count, projects with no declared profile to another, and the pending line splits; the Cursor shim passes --family cursor); label from profile_resolve.device_label(); --self-test runs the 2ff02e7 oracle.

## check-secrets.py

Stdlib scan of git-tracked files for well-known secret shapes (PEM, AKIA, GitHub/Slack/Anthropic
keys). Does not echo values. Skip `_archive`, lockfiles, `node_modules`, `*.example`.

`--class machine-path` enforces the contract's "never hardcode a path": it flags a home-folder
path with a real account name (`/Users/<name>/`, `/home/<name>/`, the Windows drive form) in the
shared layers. Placeholder names (`<name>`, `you`, `runner`, `fixture`, …) never count. Out of
scope, because they record where things ran: `07-projects/`, `05-artifacts/`, `_archive/`, the
session logs and fragments, and the mirrored agent memory. Output is `path:line` only. Counts
ratchet against `02-shared-references/machine-path-baseline.json`, which may only shrink:
`--baseline-check` (harness quality lane and CI) fails on a count above it, `--write-baseline`
lowers it and refuses growth, `--report` lists every hit. To clear a hit, write the path relative
to the workspace root or with a placeholder.

```
python3 09-tools/check-secrets.py
```

Secret-shape scan (exit 1 on a hit) plus --class employer-substance (H25, report-only): emp-url/emp-path/emp-slug/emp-quote as path:line rule, --baseline-check / --write-baseline ratchet, --self-test.

## backup-projects.py

Finds leaf project folders under the projects root with no git repo and, only on `--apply` by a human at a terminal (agent_check), turns each into a repo and pushes it to a new private `gh repo create <personal owner>/<name>` repo; the default run is a read-only dry run, only positively personal folders qualify (profile_resolve tables, employer globs, neighbouring repos), secret/size blockers reuse check-secrets, `--public NAME` is per folder, existing GitHub repos are skipped; `--self-test`, TestBackupProjects.

```
python3 09-tools/backup-projects.py                                   # dry run
python3 09-tools/backup-projects.py --apply [--only NAME,...] [--public NAME,...]
```

## artifact-find.py

C2 — query the artifact registry instead of ingesting it.
`06-context/artifact-registry.md` is **~6,942 tokens**, and the contract used to tell every
agent to read it at session start: the largest recurring item in the session floor after
AGENTS.md itself. An index is for looking things up.

| Call | Cost |
|---|---|
| reading the file (the old read-order) | 6,942 |
| `--list` (every group + entry name) | 575 |
| `--path 07-projects` | 513 |
| `artifact-find.py "lcars"` | 100 |

Same fix already applied twice: `skills.registry.json` → `skill-loadset.py`, and
`08-knowledge/_INDEX.md` → knowledge-hints plus the router parsing the index server-side.

`--check` is half the tool. A retrieval layer is only as good as the structure it reads, so
the thing that queries the file also polices its shape — drift the format and queries start
missing *silently* instead of failing loudly. It runs in CI and at session-end, right after
the step that writes to the registry.

```
python3 09-tools/artifact-find.py "session state"
python3 09-tools/artifact-find.py --path 05-artifacts
python3 09-tools/artifact-find.py --list
python3 09-tools/artifact-find.py --check
```

## nightly.py

A4 — the executable form of [[nightly-maintenance-recipe]]. **Wrapper only; nothing
schedules it.** One command instead of re-reading a markdown list and hand-sequencing eight
CLIs, which is the token cost the recipe was paying every time.

`fold` (compact-sessions) → `rebuild` (fixpoint: build-registry → build-related → build-registry,
skipped as `noop` when related wrote nothing → build-trigger-routes; MUTATING) → `verify`
(workspace-harness, read-only) → `watch` (ds-source-watch --check, advisory) → `commit`
(**opt-in**; stages exactly the paths this run wrote, refused on a red tree).

`--check` writes nothing and exits 1 on drift. `--scope all|staged|session:<id>|range:<R>` sets which
dirty paths are yours (the rest are foreign, exit 4); `--budget` and `--step-timeout` mark overrunning steps SKIPPED (exit 3);
`--json` lists written and foreign paths per step; `--lane pre-commit` judges the staged skill
sources and prints the two fix lines; `--self-test` runs the hermetic fixtures (X1 replay, timed
SessionEnd accelerator).

```
python3 09-tools/nightly.py --dry-run
python3 09-tools/nightly.py --phases rebuild      # the generator fixpoint
python3 09-tools/nightly.py --check --phases rebuild
python3 09-tools/nightly.py --commit              # + commit the written paths
python3 09-tools/nightly.py --self-test
```

## validate-evidence-grades.py

A9 — a report may not stamp `VERIFIED` without saying what verified it. Any report using the
evidence-grade vocabulary 3+ times must declare the legend and name a re-runnable detector.
`--strict` additionally requires the six pre-registration fields from
[[experiment-validity-baseline]], but only on genuinely experiment-shaped documents (two
distinct signals) — one bare "experiment" is usually a trigger word in a routing table.
`03-skills/` is exempt: it defines the vocabulary.

```
python3 09-tools/validate-evidence-grades.py
python3 09-tools/validate-evidence-grades.py --strict
```

## prompt_route.py

The one Layer-0 matcher (H7). Every surface routes through it: the Claude dispatcher
(import), `ws_hook.py --event user-prompt` (subprocess), the Cursor compat shim, and every
hookless shell through the neutral `ws route --stdin` (the Cursor and Codex steers). It
reads the brain checkout (neutral pointer first), never the cwd, so it works from any repo
and writes nothing there. A non-user turn (surfaces.json `non_user_envelopes`, e.g. a
background task notification, X2) routes nothing; a non-curated single-word trigger inside
a matched multiword key is suppressed (longest match); curated gates never are. In
`--payload` mode (the hooks) a routed user turn appends one line to this device's
`~/.config/snds-workspace/telemetry/routes/YYYY-MM.jsonl`: `{ts, host, session, targets,
triggers}`, where `targets` is every vault path the hints named. The prompt is never written.
It writes only when that config folder exists, and `WS_ROUTE_LOG=0` turns it off.
`change-ledger.py` reads it for the dead test and the session window.

```
ws route --stdin <<'EOF'
<the request>
EOF
python3 09-tools/prompt_route.py --stdin --payload --host cursor < payload.json
python3 09-tools/prompt_route.py --utterance "…" --format json
python3 09-tools/prompt_route.py --self-test      # hermetic: fixtures/prompt_route/
```

## evaluate-surface-trajectories.py

Per-surface routing trajectories. `evaluate-skill-routing.py` proves the **matcher**
routes correctly; this proves each **surface actually delivers** it, by running the
command that surface really invokes.

| Surface | Entry point |
|---|---|
| `claude-code` | `.claude/hooks/dispatcher.py user-prompt` (stdin JSON, `CLAUDE_PROJECT_DIR`) |
| `cursor`, `codex` | the steer `ws route --stdin <<'EOF' … EOF` through `/bin/sh` and the real `00-bootstrap/dist/ws`, scrubbed env |
| `cursor-hook` | `09-tools/cursor-prompt-route.py` (compatibility shim; the live `beforeSubmitPrompt` registration is retired) |
| `shell-agent` | `09-tools/skill-loadset.py --json` — any agent with a shell and no hook |
| `claude-chat`, `aider` | literal readers: the route source their entry files name (digest or `trigger-routes.json`) |
| `hookless` | no executable path (web ChatGPT/Grok/Perplexity); its adapter file is asserted statically |

Per case: `expect_paths`, `forbid_paths`, `expect_header`, `expect_empty`, `cwd`
(`employer-shaped`: a temp repo that must stay byte-identical and never reach the payload),
and **`parity`** — the parity surfaces (surfaces.json hookable `minimum_surfaces`) must
deliver an identical set of workspace paths. Plus structure: an AST one-matcher guard over
every entry point and registered user-prompt command, the steer lines, and digest drift.

Why: on 2026-09-15, six of the 48 routing fixtures delivered a different file set on Claude
Code than on Cursor. Cursor had no Layer-1 lexical fallback; the Claude hook dropped a
knowledge hint when the same trigger already produced a curated hit. Both wrong, opposite
directions, invisible because nothing ran both. Now 0 divergences, and a gate that says so.

```
python3 09-tools/evaluate-surface-trajectories.py --check
python3 09-tools/evaluate-surface-trajectories.py --utterance "qa this screenshot"
python3 09-tools/evaluate-surface-trajectories.py --self-test
```

## workspace-harness.py

The reusable test harness: **quality · connections · tokens** in one report card.
Stdlib-only, read-only, deterministic — no clock dependence, no LLM judgment in the
pass/fail path.
Token budgets are gated on the bytes/4 estimate on every machine; where `tiktoken` is
installed the exact count is printed beside it and never gated.

- **quality** runs the documented enforcement chain as subprocesses (`--check` modes,
  so the tree is never mutated) and aggregates exit codes. Reimplements nothing.
- **connections** is what nothing else checks: do Layer-0 route paths resolve, can an
  agent actually **reach** every skill (own triggers / an ancestor in some chain / a
  named route — `related` does not count, it never auto-loads) and every knowledge
  entry (hint / `_INDEX` `Triggers:` / `trigger_words`), do hub chains ascend in order,
  do `_INDEX` wikilinks resolve the way `prompt_route.py` resolves them, do the CLIs
  the contract names exist, and does every `python3 09-tools/<x>.py --flag` a `SKILL.md`
  or the contract writes still name a real script and a flag its source spells
  (`skill-commands`; read as text, never run). Skills reachable only through their hub's prose are counted
  and reported, not failed. `component-parity` (W1-11) holds every `shared` component in
  surfaces.json `component_scopes` to parity on the hookable minimum surfaces (claude-code,
  cursor, codex): a missing, advisory or unverified cell is a gap unless it carries a live
  `parity_waiver`. `parity_gate: report` lists gaps and passes; `enforce` fails them.
- **tokens** prices the traversal: contract floor → session floor → load-set p50/p95/max
  → worst-case legal request → the banned-ingest number routing exists to avoid.
  `BUDGETS` are a regression gate; raising one is a deliberate, reviewable diff.
  `ALWAYS_LOADED_BYTES_CEILING` pins the always-loaded files at their 2ff02e7 byte sizes.

**On Windows** the quality lane runs inside `win_compat.py`: a throwaway home with no `gh` login, fixtures'
`HOME` honoured, and stubs on `PATH` that really intercept. Run it through this harness or `test-validators.py`,
not a tool's `--self-test` alone: without the sandbox a fixture's fake home can be the real one. A gate that cannot
run there (no symlink privilege, no mode bits) prints `SKIPPED (Windows): <why>` and exits 3, and the verdict reads
`PASS, PARTLY VERIFIED` and names those gates: exit 0 does not mean they were verified. Developer Mode unlocks the
symlink ones. Everywhere else exit 3 stays a failure, so a skip can never reach CI.

`--self-test` proves each check can fail — a detector that only ever passes is decor.

```
python3 09-tools/workspace-harness.py              # all three lanes
python3 09-tools/workspace-harness.py --connections --tokens
python3 09-tools/workspace-harness.py --json --stamp
python3 09-tools/workspace-harness.py --self-test
python3 09-tools/workspace-harness.py --parity         # parity gaps in plain words
```

The stamp says what it covered, not only the result: `verdict` (PASS · PASS, PARTLY VERIFIED ·
FAIL; one lane alone or any skipped gate is never a full PASS), `lanes`, `skipped` (gates that
did not run to the end), `inputs` (a hash of the index, the stamp itself left out) and `dirty`
(tracked files that differed from the index when it was written). `--stale` compares `inputs`
with the tree now and runs no gate: 0 current · 1 stale · 2 missing.


## profile_resolve.py

Declared resolver (H2): device, repo, where, scan, audit, detect, agent-check, gitcaps and validate-tables over devices.json and context-remotes.json; the one home for load_table, detect_surface, normalize_remote and agent_check. --self-test runs synthetic fixtures.

H22 adds `policy` (action-class policy over the committed action-policy.json, most restrictive per invocation), `classify` (verb map + hook_bypass) and `vetted-status` (pinned blob check); `vetted_context`, `lift_env` and `append_receipt` serve vetted scripts.

H17 adds `identity` (expected identity, I1/I2 hits, device-mismatch flag), `override` (human-only, TTY, <=24h, non-employer; suppresses the flag only) and `floor` / `floor_decide` (the Claude git floor behind the v5 overlay's config-based floor hook).

### Owner overlay (W3-3): non-git folders under projects_root

A folder with no git remote has no owner in `context-remotes.json`, so the resolver calls it `unknown` and wall_guard R4 reports a would-ask. Its owner is declared per device in `~/.config/snds-workspace/control/owners.json`, never in this repo: naming work folders here would leak employer project names, and the public table stays class-level.

```json
{"schema_version": 1, "device": "<devices.json id>", "folders": {"<path relative to projects_root>": "employer|personal"}}
```

- `employer` tightens exactly like an `employer_path_globs` hit, on any device, including a repo inside the folder.
- `personal` loosens only a folder that is not inside a git repo, when the file's device is this device, no employer glob matches the folder or anything beneath it, no employer overlay entry sits beneath it, its `PROJECT.md` declares nothing stricter, and every repo beneath it is positively personal or a third-party clone (the backup-projects checks). An agent chain never opens those repos, so only the checkout cache vouches for them. A path inside a repo beneath the folder is decided by that repo's remotes. Otherwise the entry is ignored and the reason says why (reasons never name the folder). Conflicts: most restrictive wins.
- `owners list` works for any caller. Under a Claude chain, employer folder names are withheld.
- `owners set FOLDER work|personal` and `owners unset FOLDER` need Sean at a terminal (`agent_check` plus no Claude family, the `override` test). An agent is refused for `work` too: `control/` is the human-only directory that wall_guard R6 guards, an employer entry records a work folder name, and an agent can already tighten through `PROJECT.md`. `set personal` runs the loosen checks first and refuses if they fail. The file is written 0600 and atomically, and `control/` is never created (run `workspace-doctor.sh --install-pin`).

```bash
python3 09-tools/profile_resolve.py owners list
python3 09-tools/profile_resolve.py owners set "<folder>" work
python3 09-tools/profile_resolve.py owners set "<folder>" personal
python3 09-tools/profile_resolve.py owners unset "<folder>"
```

## 00-bootstrap/doctor/pin_lib.py

Pinned lib under ~/.config/snds-workspace: pin/current/lag with the real-home guard; --self-test.

## 00-bootstrap/doctor/installers.py

Human-run installers behind workspace-doctor.sh --install-*/--uninstall-*: refusal on agent/no TTY, diff, y/N, .ws-bak backups, install log, byte-exact uninstall; --self-test (incl. doctor modes).

## ws_hook.py

Neutral hook core (H19): payload adapters, host filters, dedupe claims, budgeted session-start card, output dialects, redacted probes (`probe-env`, `probe-promote`) and the `--host git --floor claude` adapter. `--event user-prompt` runs the vault's `prompt_route.py` (H7) and renders its hints in the host dialect. `--self-test`, `--self-test-shell`.

Host filters read the payload on stdin and exit 3 only on verified evidence, 2 when no host is verified: `host --skip-any H[,H...]` exits 3 when the acting host is in the set and 0 when a verified host is outside it; `host --skip-unless H[,H...]` is the complement (3 when a verified host is outside the set, 0 when it is in it); `host --skip-unless-layer LAYER` is `--skip-unless` with the set read from surfaces.json, the `loaded_by` of that layer (an unknown layer gives 2). The boot shim `workspace-sessionstart.sh` uses `--skip-unless-layer claude-project` inside the workspace, so it defers to the project hook only for the hosts that load that layer.

H23 adds the touch ledger and the sweep entry. `--event post-tool` appends `{repo, path, tool, ts, host}` lines to `~/.config/snds-workspace/telemetry/sessions/<sid>.touched` from Claude PostToolUse (edits and Bash), Cursor afterFileEdit and afterShellExecution, and Codex PostToolUse (apply_patch and Bash); a shell command records its repo with no path. It never imports profile_resolve, never prints, fails open, and writes nothing until `telemetry/` exists. `sweep --host H` (a session-start registration on every hooked host) runs the pinned sibling `closure.py` sweeper within its budget and prints only the host's noop.

## closure.py

Session closure per touched repo (H23) and H25's fragment limits. `plan --session SID|latest [--json] [--family F]` reads the touch ledger (no ledger: `git status` over the workspace and the checkout cache; a Claude session reads only the workspace and positively personal repos), classifies each repo through `profile_resolve`, and prints one action per repo: `workspace` (fold, rebuild, verify, commit, push under the resolved identity), `commit-push` or `hold` (positively personal), `handoff` (not positively personal, from Claude: a note and vetted housekeeping only, never git) or `branch-pr` (from Cursor or Codex: feature branch and PR, never the default branch). `ws closure …` is the neutral entry. `fragment --session SID PATH` applies the H25 limits in place: a fragment from a session that touched a repo that is not positively personal keeps only `{slug, status, PR URL if allowed}` for it (an opaque id and no URL in this public vault); `compact-sessions.py` applies the same limit at fold time. `sweep [--dry-run] [--json]` is the session-start sweeper by hand: for each dead session (no ledger, claim or baseline activity for 4 h) it commits only the mechanical workspace leftovers no live session claims (its `06-context/sessions` fragment and the fold and rebuild outputs), under the resolved identity, and never pushes; substantive leftovers become one notice in `telemetry/closure-notices.json`, which `session-status.py` shows on the card. `--self-test` runs `fixtures/closure/cases.py`; TestClosure runs the same cases.

## change-ledger.py

The change evaluator's ledger (Synapse plan 16, D182–D190). Every change self-improve makes records the decision rule it was made on, a test that proves it, and a window; when the window ends, the test runs and a verdict is appended. `06-context/change-ledger.jsonl` is append-only: `change` rows `{id, ts, ref, class, guess, test, window_days, surface, family, device, note?}` and `verdict` rows `{id, ts, verdict, evidence, by}`. Tests are `route` (the utterance loads every `expect` skill in order and no `forbid` skill, via `skill-loadset.py --json`; with `exact`, nothing outside the expected skills' registry load chains may load, which catches a trigger thief), `check` (a `09-tools/*.py` script exits 0; an exit code the test lists under `inconclusive` is probation, since the script ran and could not decide), `repeat` (the rule-of-three pattern has no row after the change), `cost` (a harness token metric stays inside its budget and within `max_increase`, default 200, of the baseline `add` records) and `none` (only Sean closes it). A row with `--fires <paths>` also gets the dead test and the session window (D185): it's dead when no routed turn in this device's route log (`prompt_route.py`) reached those paths, and its verdict waits for `window_sessions` (default 5) relevant sessions, up to four times `window_days`. With no route log, or one that starts after the change, the dead test is skipped and the evidence says so. The log is per device, so dead means "not used here". Verdicts: holds · probation (the test couldn't run or couldn't decide; each one restarts the window, and a second is an ask to Sean) · regressed · dead. `add … [--print]`, `list [--open]`, `due`, `check [--due|--id] [--write]` (session-end step 5.6), `verdict` (Sean's), `validate` (the harness's `check_change_ledger`, connections lane), `find <words> [--failed]` (the lookup self-improve runs before a mint: every change whose own text holds all the words, with its latest verdict, so a fix that regressed or came back dead is not minted twice) and `mints [--days N]` (a skill, `09-tools` script or knowledge entry git saw added in the last 30 days, and after the ledger itself, that no row names by path, adding commit or `fires`; a list, never a failure). The session card shows due and regressed counts, how many open changes are waiting on Sean after a second probation, and the count of recent mints with no row; the harness note carries that count too, so an empty ledger can't pass for a quiet one. A regressed change becomes an ask, never a revert. `--self-test` carries the cases; CI runs it.

## capability-trial.py

Capability trials ([decision-capability-trials](../06-context/memory/decision-capability-trials.md)): every 3D tool the vault adopts or pilots is a guess that it moves renders measurably closer to a project's northstar reference, and this tool holds the evidence for and against that guess. The register is `02-shared-references/capability-trials.json`: one entry per trial with `status` (pilot · adopted), `kind`, `role` (producer · instrument · reference · fabrication), `serves` (realtime, prerendered), a one-sentence `guess`, the tool's documented `claims` (each a `probe`, an argv list run with no shell in a fresh temp directory plus an `expect` on exit code, output or a written file, or a `manual` reason), and for an instrument an optional `calibration` block that names its metric command before any calibration runs. The ledger is `06-context/capability-trials.jsonl`: append-only, four row kinds, written only by this tool; `validate` re-derives each row's verdict from its own numbers and refuses one that does not follow, and the gate counts only rows that validate.

- `probe <id> [--claim C] [--python PATH] [--write]` runs the claims and records pass · fail · error per claim and device. A probe whose tool is absent is skipped: printed, never recorded, never a failed claim. A recorded result counts only for the probe that produced it (`probe_sha` covers the command, its inputs and its expectation), and a recorded failure is cleared by a pass, never by an edit. A check that declares a key for a paid service is held unless `--allow-paid` is given, and the trial's other checks do not inherit that key. The register is linted as a safety boundary: no shell, wrapper or installer, `npx` only with `--no-install` first, `curl` only with read-only flags and output inside `{tmp}`, no secret in a header.
- `impact --id --project --northstar --mode --reference --baseline A A2 --candidate B [--write]` is the producer's evidence. `vqa.py compare` measures each arm against the same-pose reference. The candidate is `improved` only when the primary metric (`flip_mean`) beats twice the spread of two or more distinct baseline captures and 5 percent of the distance left to a perfect match. The row must stand on a committed, Literal northstar row that names the reference file. One capture cannot prove both delivery modes. A baseline that moved since the last record only resets the footing (`rebaselined`), and one that got worse never becomes the footing.
- `calibrate --id --reference --benign A A2 --planted D… [--write]` is the instrument's evidence, with the metric command read from the trial: every planted defect must score clear of every benign variant by the benign spread, and a missed defect stays open until a later calibration catches that same file (editing the command clears nothing). A profiler or debugger with no number of its own can hold by an `impact` gain made with it.
- `reference --id --project --northstar --mode --plate --capture [--write]` is the reference's evidence: a named plate measured against a capture.
- `gate <id>` reduces a trial to one exit code: 0 holds, 1 failed (a claim that passed before now passes on no device, a calibration missed a planted defect, or the measure got worse and never better), 2 unproven or outside the rendering bar. A check that has only ever failed is disputed, not a verdict: a probe nobody has seen pass may itself be wrong, so the trial stays unproven and `report` asks for a diagnosis. A gain that made a secondary metric worse does not hold. Fabrication never exits 0; Sean decides.
- Deadlines are `change-ledger.py`'s: each trial has a change row whose test is `check` on `capability-trial.py gate <id>` with `"inconclusive": [2]`, first checked at half the trial's window (30 days for a pilot, 60 for an adopted pick, from the register's `bar`). Unproven at the first check is probation; at the second it is an ask to Sean. Nothing is removed automatically; a trial Sean removes moves from `trials` to `retired` and keeps its ledger rows.
- `list [--status] [--json]`, `cap <id>` (one registry entry with its trial, so nobody ingests the registry file), `report [--json]` (grouped by what Sean is asked), `validate` (register shape and probe lint, the bar, ledger rows, every registry `status` linked to a trial, one well-formed change row per trial; in the harness quality chain).
- `--self-test` plants defects (a typed row, a verdict typed over its numbers, a drifting baseline, a gain inside the noise, a capture reused for a second mode, a one-frame "clip", an anti-reference row, a loosened expectation, unsafe probes and more) and must catch each; TestCapabilityTrial and the quality chain run it.

## rule_of_three.py

The rule-of-three instance log and growth check (H14). `06-context/rule-of-three.jsonl` holds one row per observed instance of a repeated pattern: `{ts, pattern, instance_ref, surface, family, device, target?, note?}`, where `instance_ref` is a clone-visible repo path or a commit SHA (never a session-log anchor) and `target` is the resolution (skill, check, knowledge or decision path) or the new hub the rows justify. `add --pattern <slug> --evidence <path-or-sha> [--target <path>] [--note <text>] [--print]` stamps ts, and stamps surface and family from `profile_resolve.detect_surface()` (an unknown surface id is refused) and device from `current_device()`; `--print` emits the copy-ready row for a shell-less surface. `list` shows each pattern's count and status (watching · resolved · debt). `check` is what the harness's `check_rule_of_three` (connections lane; CI is the backstop) runs: malformed rows, unresolvable evidence, a pattern at three instances with no target that `rule-of-three.baseline.json` does not grandfather, a hub or foundation not in the baseline without three targeting rows (a command-hub with a `HUB_DETECTORS` row is exempt), a framework not in the baseline with fewer than three consumers, and a baseline that grew relative to `WS_RULE3_BASE_REF` (CI: the push's before or the PR base) or HEAD. `baseline --write` only ever shrinks it. TestRuleOfThree and `workspace-harness.py --self-test` carry the cases.

## 00-bootstrap/doctor/render_shims.py

Renders every hook registration file from 02-shared-references/surfaces.json (H16). `--check` covers Rule C coverage, Rule R one-registration, drift and wrapper sha; also `--write`, `--list --json`, `--install-state --json`, `--rev`, `--verify-canonical` and `--self-test`.

H17 adds the Claude overlay env emitter (`overlay` output field, v4 reproduction kept for proof; `--emit overlay-env`), the `claude-identity-inc` output and `--emit identity-inc --device ID`. `--rewrite-audit [--json]` is report-only (residual H17-R9): it reads the git config files, not the overlay env, and reports URL rewrites that can undo the transport block; `workspace-doctor.sh --check` prints a NOTE when it finds one.

## git_lanes.py

Global config-based git lanes for every local committer (H18): one rendered include (`render [--check]` → `00-bootstrap/dist/git/lanes/ws-lanes.inc`, five `hook.ws-lane-*` hooks for pre-commit, commit-msg, pre-merge-commit, pre-push and prepare-commit-msg) that only a human installs with `workspace-doctor.sh --install-git-hooks` (git >= 2.54; the installer refuses without a pinned `git_lanes.py` or without a `git@<device>` record showing config hooks). Each lane execs the pinned copy (`hook EVENT`), decides without writing anything, and picks its lane by repo profile: employer (I1 over the commit identity and every commit and tag in a pushed range; R2 report-only), workspace (plus the H1 `nightly.py --lane pre-commit`), personal (device-mismatch flag only), unknown (agents WARN). The one writer is the H10 trailer lane (prepare-commit-msg): in the workspace, and in a positively personal repo that opts in with `git config ws.laneTrailer true`, it adds `Workspace-Lane: <surface>/<family>/<device>` to the message file and nothing else; never in an employer or unknown-owner repo; any error writes nothing. A Claude chain first gets `profile_resolve.floor_decide`, so a lane is never weaker than the Claude floor. Infrastructure errors allow with a notice. `audit [--repo DIR]... [--cache]` is the `workspace-doctor.sh --check` detector for config entries, at any scope, that replace, clear or disable a lane, and for lane keys outside the include (exit 0 clean, 1 findings, 3 not installed). `--self-test` runs unit cases plus `fixtures/git_lanes/lane_cases.py`; TestGitLanes runs the same fixtures.

## gate_override.py

Sean's gate override ([decision-gate-override-by-sean](../06-context/memory/decision-gate-override-by-sean.md)). `intent` is the prompt hook: Sean's typed `override <gate>` (never pasted, quoted, fenced or another session's text) mints a 30-minute, single-use grant in `control/grants/`. `guard` is the PreToolUse hook: it turns `ws-hook override apply` into the app's Allow prompt quoting him, denies it with no grant for the session, and denies agent writes to the ledger and signers file. `apply --gate H25 [--path P]` signs one line into `02-shared-references/gate-overrides.jsonl` and stages it; `apply --gate GATE` lets the pre-push hold pass HEAD once. `grant` and `keygen` are human-only (plain terminal). `check [--base REF]` is the CI step (every line verifies, append-only, no signer change in the same range); `list [--json]` is what Synapse's History place reads. check-secrets adds verified H25 counts to the baseline for the comparison; the baseline file never grows. Verifying needs OpenSSH's `ssh-keygen`. On a machine without it no line can be verified, so every line allows nothing and the H25 check fails there; `unverifiable()` lets check-secrets say an override line names those counts instead of asking for the content to be removed.

## fixtures/git_lanes/

`lane_cases.py`: temp-HOME fixtures for the git lanes, installed by the real installer; employer-shaped, personal, unknown-owner and workspace-shaped temp repos over local bare remotes, byte-identical checks including `.git/`, audit findings and the declared bypass residuals (git >= 2.54; otherwise the cases skip).

H15 adds the wall guard's outputs: the pre-tool registrations for Claude Code (matcher generated from `tool_families`), Cursor and Codex, the Codex rules-file belt, `wall-belts.json` (paste-only lists for hosts without hooks) and `claude-permissions-template.json`. `--emit claude-permissions --device ID` expands the template for one device (employer checkouts from the checkout cache, employer vault folders from the vault) on stdout; nothing machine-specific is committed. The table checks refuse a report-only R1, R3 or R6 and a host override that relaxes a rule.

## wall_guard.py

The workspace-owned wall guard (H15): one `decide()` over the action-policy table for every hooked host. Host payloads (Claude Code, Cursor, Codex, VS Code, Gemini, Copilot CLI, Windsurf, Cline) become shell, file, MCP or URL actions; the verdict renders in the host's dialect (a route renders as deny plus a handoff line). Which rules enforce and which only log a would-deny to `telemetry/wall-guard.jsonl` is `surfaces.json` `wall_guard.rules` (R1, R3 and R6 enforce; R2, R4, R6c and R7 are report-only during the rollout window). A detection discount needs a verified host payload; no environment variable turns a deny into an allow. It fails open on its own errors (declared, H17-R8 class), and text parsing can be evaded (H17-R10).

```bash
python3 09-tools/wall_guard.py decide --host claude-code --command "git status" [--cwd DIR] [--json]
python3 09-tools/wall_guard.py report [--days 14] [--json]     # would-deny counts for the rollout decision
python3 09-tools/wall_guard.py probe-setup                     # human: scratch repos for the live probes
python3 09-tools/wall_guard.py probe-record --host cursor      # human: writes probes/wallguard-<host>@<device>.json
python3 09-tools/wall_guard.py --self-test
```

`ws-hook-repo.sh` is the repo-relative entry for committed shims (a cloud VM has no `$HOME` wrapper). The corpus, host goldens and the floor, lane and belt agreement cases live in `fixtures/wall_guard/`; `TestWallGuard` in test-validators.py is the exit-gate class.

## workspace_mcp.py

The workspace MCP server for MCP-only hosts (H21; decision D-W3-3 replaces workspace-fs with it): stdio JSON-RPC, stdlib only, no HTTP transport. Read tools run the same CLIs every surface runs: `session_status` (session-status.py for the client's family), `route` (prompt_route.py; the output equals the CLI's), `loadset`, `resolve` (status fields only), `policy` (the answer only, never recorded), `guard_check` (wall_guard.decide plus the server's own verdict), `context_load`, `skills_load`, and the vault-only `read_file`, `list_directory` and `search_files`. Writes go through `write_file`, `edit_file` and `session_end` (a `06-context/sessions/<id>.md` fragment) only: vault-only (root = the nearest ancestor holding AGENTS.md), no symlink followed, and refused for employer vault folders (`wall_guard.employer_vault_folders`), generated files (`closure.GENERATED`, the skill-wrapper roots and marker, every render_shims output), wall and control files, the pinned guard code and the server itself, and content that adds secret or employer-substance hits. Every write is stamped with the MCP clientInfo (Claude* -> family claude) and appended to the H23 touch ledger. Employer folders are refused and hidden for every client (clientInfo is self-reported, so nothing loosens on it). Declared gaps: only writes through this server are guarded; the Cowork shell, desktop control, the browser and Desktop Extensions write around it.

```bash
python3 09-tools/workspace_mcp.py --self-test           # TestWorkspaceMcp runs the same cases
workspace-doctor.sh --install-mcp=claude-chat-desktop   # human-run: replaces workspace-fs (backed up)
workspace-doctor.sh --install-mcp=claude-code           # user MCP config (~/.claude.json)
workspace-doctor.sh --install-mcp=codex                 # replaces [mcp_servers.workspace-fs] in ~/.codex/config.toml
workspace-doctor.sh --uninstall-mcp=<host>              # byte-exact restore, or keyed if the host rewrote the file
```

The registration snippets are rendered by `render_shims.py` (`render: mcp-registration`, `00-bootstrap/dist/mcp/`); `--install-shims` never installs them.

## fixtures/identity/

Synthetic identity tables, the v5 overlay golden and `floor_cases.py`: hook-level floor, hasconfig include and `--install-claude-overlay` fixtures on a temp HOME (git >= 2.54 for the floor; otherwise the cases skip).

## fixtures/wall_guard/

`cases.py` builds a synthetic world (temp HOME, synthetic owners, real git repos, a pinned fixture script, a checkout cache) and runs one corpus through the host payload templates in `goldens/`, the Claude git floor, H18's lane entrypoint when present, and the belts. Used by `wall_guard.py --self-test` and TestWallGuard.

## fixtures/nightly/

Hermetic fixtures for nightly.py and dispatcher.py self-tests: temp vault from the real generators, X1 replay, timed SessionEnd, fake resolver modules, host-shaped payload copies.

## eslint-off-system/

Reusable ESLint rules that ban raw color literals and Tailwind arbitrary
values in product repos. Doctrine: [[llm-safe-design-system-expressiveness]]
+ [[agent-output-rails]]. Each product repo owns its config and allowlists
its token SSOTs. LCARS vendors a copy under `eslint/off-system/`.

```
# see 09-tools/eslint-off-system/README.md
```

## shadcn-lint/

Independent product-repo design-system lint service (`@shadcn/lint` + token-tier
overlay). Not vault CI. Not an extension of `eslint-off-system/`. Doctrine:
[[shadcn-lint-token-tiers]] + [[decision-shadcn-lint-independent-service]].

```
python3 09-tools/shadcn-lint/probe.py --self-test
# overlay + eslint.ds.config.mjs wiring; not vault CI
# see 09-tools/shadcn-lint/README.md
```

---

These tools assume only a git checkout + Python 3 — no Google Drive, no vendor-specific file bridge.
The retired Drive-sync monitors (`drive-audit.py`, `drive-monitor.py`) live in `_archive/`
with provenance in `_archive/ARCHIVE-LOG.md`.
